import sqlite3
import json
import os

def generate_samples():
    db_path = 'peblo.db'
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found. Run the server and ingest a PDF first.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    samples = "# Peblo AI Challenge - Sample Outputs\n\n"
    
    # 1. Database Schema
    samples += "## 1. Database Schema\n```sql\n"
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    for table in tables:
        if table[0]:
            samples += f"{table[0]};\n"
    samples += "```\n\n"
    
    # 2. Extracted Chunk Sample
    samples += "## 2. Extracted JSON Content (Chunk Sample)\n```json\n"
    try:
        cursor.execute("SELECT id, document_id, content, chunk_index FROM chunks ORDER BY rowid DESC LIMIT 1;")
        chunk = cursor.fetchone()
        if chunk:
            chunk_json = {
                "id": chunk[0],
                "document_id": chunk[1],
                "content": chunk[2][:200] + "...",
                "chunk_index": chunk[3]
            }
            samples += json.dumps(chunk_json, indent=2)
        else:
            samples += "// No chunks found in database."
    except Exception as e:
        samples += f"// Error fetching chunks: {str(e)}"
    samples += "\n```\n\n"
    
    # 3. Generated Quiz Questions
    samples += "## 3. Generated Quiz Questions\n```json\n"
    try:
        cursor.execute("SELECT id, question_text, options, correct_answer, difficulty FROM questions ORDER BY rowid DESC LIMIT 3;")
        questions = cursor.fetchall()
        q_list = []
        for q in questions:
            q_list.append({
                "id": q[0],
                "question_text": q[1],
                "options": json.loads(q[2]) if q[2] else None,
                "correct_answer": q[3],
                "difficulty": q[4]
            })
        if q_list:
            samples += json.dumps(q_list, indent=2)
        else:
            samples += "// No questions found in database."
    except Exception as e:
        samples += f"// Error fetching questions: {str(e)}"
    samples += "\n```\n\n"
    
    # 4. API Response Sample (Quiz Retrieval)
    samples += "## 4. Example API Response (GET /api/quiz)\n```json\n"
    api_sample = {
        "sessionId": "5629c32a-3f6e-4e01-97f5-6b419b7d71c7",
        "documentId": "101bfe70-77ef-45ba-b62c-533c52fe4264",
        "difficulty": 1,
        "questions": q_list[:2] if 'q_list' in locals() and q_list else []
    }
    samples += json.dumps(api_sample, indent=2)
    samples += "\n```\n"
    
    with open('SAMPLE_OUTPUTS.md', 'w', encoding='utf-8') as f:
        f.write(samples)
    
    conn.close()
    print("SAMPLE_OUTPUTS.md generated successfully.")

if __name__ == "__main__":
    generate_samples()
