import os
import shutil
import uuid
import json
import random
import datetime
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List

import database_setup as db_models
from services import pdf_service, llm_service, adaptive_service, tts_service
from schemas import QuizResponse, AnswerSubmission, SubmissionResponse

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Database on startup
    db_models.init_db()
    yield

app = FastAPI(title="Peblo AI Challenge Backend", lifespan=lifespan)

# Dependency for database session
def get_db():
    db = db_models.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Peblo AI Challenge Backend (Python/FastAPI/SQLite) is running"}

@app.post("/api/ingest")
async def ingest_pdf(pdf: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Ingests a PDF file, extracts text, chunks it, and stores it in the database.
    """
    try:
        # Save uploaded file
        upload_dir = "uploads"
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
            
        file_path = os.path.join(upload_dir, pdf.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(pdf.file, buffer)

        # Process PDF
        text = pdf_service.extract_text_from_pdf(file_path)
        cleaned_text = pdf_service.clean_text(text)
        chunks_text = pdf_service.chunk_text(cleaned_text)

        # Store in DB
        doc_id = str(uuid.uuid4())
        db_doc = db_models.Document(id=doc_id, filename=pdf.filename)
        db.add(db_doc)
        
        for i, content in enumerate(chunks_text):
            chunk_id = str(uuid.uuid4())
            db_chunk = db_models.Chunk(id=chunk_id, document_id=doc_id, content=content, chunk_index=i)
            db.add(db_chunk)
            
        db.commit()
        return {"message": "PDF ingested successfully", "documentId": doc_id, "totalChunks": len(chunks_text)}
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.post("/api/generate-quiz")
async def generate_quiz(documentId: str = Body(..., embed=True), db: Session = Depends(get_db)):
    """
    Generates quiz questions from ingested document chunks using LLM.
    Includes duplicate detection using vector embeddings.
    """
    try:
        chunks = db.query(db_models.Chunk).filter(db_models.Chunk.document_id == documentId).all()
        if not chunks:
            raise HTTPException(status_code=404, detail="Document or chunks not found")

        from services import embedding_service
        total_generated = 0
        existing_questions = db.query(db_models.Question).filter(db_models.Question.document_id == documentId).all()
        existing_embeddings = [json.loads(q.embedding) for q in existing_questions if q.embedding]

        ai_failed = False
        for chunk in chunks:
            # Skip AI if it previously failed (rate limited) to save time
            if ai_failed:
                raw_questions = llm_service.generate_questions(chunk.content, documentId, chunk.id, mock_only=True)
            else:
                raw_questions = llm_service.generate_questions(chunk.content, documentId, chunk.id)
                # Check if this call resulted in mock fallback (detect failure)
                if raw_questions and "id" in raw_questions[0] and raw_questions[0].get("question_text") == "What is the primary purpose of the Peblo AI platform?":
                    ai_failed = True

            for q in raw_questions:
                # Get embedding ONCE
                q_embedding = embedding_service.get_embedding(q['question_text'])
                
                # Check duplication using the already-fetched embedding
                is_dup = False
                if q_embedding:
                    for existing_emb in existing_embeddings:
                        if embedding_service.cosine_similarity(q_embedding, existing_emb) > 0.9:
                            is_dup = True
                            break
                
                if not is_dup:
                    db_q = db_models.Question(
                        id=q['id'],
                        chunk_id=q['chunk_id'],
                        document_id=q['document_id'],
                        type=q['type'],
                        question_text=q['question_text'],
                        options=json.dumps(q.get('options')),
                        correct_answer=str(q['correct_answer']),
                        difficulty=q['difficulty'],
                        embedding=json.dumps(q_embedding) if q_embedding else None
                    )
                    db.add(db_q)
                    if q_embedding:
                        existing_embeddings.append(q_embedding)
                    total_generated += 1
        
        doc = db.query(db_models.Document).filter(db_models.Document.id == documentId).first()
        if doc:
            doc.status = "processed"
            
        db.commit()
        return {"message": "Quiz generation complete", "totalQuestions": total_generated}
    
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@app.get("/api/quiz", response_model=QuizResponse)
def get_quiz(sessionId: str = None, documentId: str = None, db: Session = Depends(get_db)):
    """
    Retrieves a set of quiz questions for a session, filtered by difficulty and documentId.
    If documentId is not provided, it defaults to the most recently ingested document.
    """
    try:
        # If no documentId, find the latest one
        if not documentId:
            latest_doc = db.query(db_models.Document).order_by(db_models.Document.upload_date.desc()).first()
            if latest_doc:
                documentId = latest_doc.id

        if not sessionId:
            sessionId = str(uuid.uuid4())
            db_session = db_models.UserSession(id=sessionId)
            db.add(db_session)
            db.commit()
            session = db_session
        else:
            session = db.query(db_models.UserSession).filter(db_models.UserSession.id == sessionId).first()
            if not session:
                session = db_models.UserSession(id=sessionId)
                db.add(session)
                db.commit()

        # Get questions matching difficulty (and documentId if provided)
        query = db.query(db_models.Question).filter(db_models.Question.difficulty == session.current_difficulty)
        
        if documentId:
            query = query.filter(db_models.Question.document_id == documentId)
            
        questions = query.all()
        
        if len(questions) > 5:
            questions = random.sample(questions, 5)
        
        formatted_questions = []
        for q in questions:
            formatted_questions.append({
                "id": q.id,
                "type": q.type,
                "question_text": q.question_text,
                "options": json.loads(q.options) if q.options else None,
                "difficulty": q.difficulty
            })
            
        return {
            "sessionId": sessionId,
            "documentId": documentId,
            "difficulty": session.current_difficulty,
            "questions": formatted_questions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/submit-answer", response_model=SubmissionResponse)
def submit_answer(submission: AnswerSubmission, db: Session = Depends(get_db)):
    """
    Submits a student's answer, updates adaptive difficulty, and generates voice feedback.
    """
    try:
        question = db.query(db_models.Question).filter(db_models.Question.id == submission.questionId).first()
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        is_correct = str(submission.answer).strip().lower() == str(question.correct_answer).strip().lower()
        
        # Save answer
        db_answer = db_models.Answer(
            id=str(uuid.uuid4()),
            session_id=submission.sessionId,
            question_id=submission.questionId,
            student_answer=submission.answer,
            is_correct=is_correct
        )
        db.add(db_answer)

        # Update Session Difficulty
        session = db.query(db_models.UserSession).filter(db_models.UserSession.id == submission.sessionId).first()
        if session:
            next_diff = adaptive_service.calculate_next_difficulty(session.current_difficulty, is_correct)
            session.current_difficulty = next_diff
        else:
            next_diff = 1 # Fallback

        db.commit()

        # Bonus: Voice Experience feedback
        feedback_text = "Correct! Well done." if is_correct else f"Oops, the correct answer was {question.correct_answer}."
        voice_file = tts_service.text_to_speech(feedback_text)
        
        return {
            "isCorrect": is_correct,
            "nextDifficulty": next_diff,
            "correctAnswer": None if is_correct else question.correct_answer,
            "voiceUrl": f"/uploads/{os.path.basename(voice_file)}" if voice_file else None
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
