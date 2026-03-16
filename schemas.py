from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class QuestionBase(BaseModel):
    type: str
    question_text: str
    options: Optional[List[str]] = None
    correct_answer: str
    difficulty: int

class QuizResponse(BaseModel):
    sessionId: str
    documentId: Optional[str] = None
    difficulty: int
    questions: List[dict]

class AnswerSubmission(BaseModel):
    sessionId: str
    questionId: str
    answer: str

class SubmissionResponse(BaseModel):
    isCorrect: bool
    nextDifficulty: int
    correctAnswer: Optional[str] = None
    voiceUrl: Optional[str] = None
