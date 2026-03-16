import httpx
import os
import json
import time

BASE_URL = "http://127.0.0.1:8000"

def run_verification():
    print("Starting Peblo AI Challenge Python Verification...")
    
    with httpx.Client(timeout=120.0) as client:
        try:
            # 1. Ingest PDF
            print("\nStep 1: Ingesting PDF...")
            pdf_path = "uploads/test.pdf"
            if not os.path.exists(pdf_path):
                # Using the original PDF if local test.pdf doesn't exist
                pdf_path = "Peblo AI Backend Engineer Challenge.pdf"
            
            with open(pdf_path, "rb") as f:
                files = {"pdf": (os.path.basename(pdf_path), f, "application/pdf")}
                response = client.post(f"{BASE_URL}/api/ingest", files=files)
            
            print(f"Ingest Response: {response.json()}")
            doc_id = response.json()["documentId"]

            # 2. Generate Quiz
            print("\nStep 2: Generating Quiz...")
            response = client.post(f"{BASE_URL}/api/generate-quiz", json={"documentId": doc_id})
            print(f"Generate Response: {response.json()}")

            # 3. Get Quiz
            print("\nStep 3: Retrieving Quiz...")
            response = client.get(f"{BASE_URL}/api/quiz")
            quiz_data = response.json()
            session_id = quiz_data["sessionId"]
            questions = quiz_data["questions"]
            print(f"Retrieved {len(questions)} questions for Session: {session_id}")

            if questions:
                q = questions[0]
                # 4. Submit Answer (Simulate correct)
                # Note: In a real test we'd need the correct answer from the DB or LLM output
                # Here we just show the call works.
                print("\nStep 4: Submitting Answer...")
                # We fetch the correct_answer directly from DB or assume it for the mock
                response = client.post(f"{BASE_URL}/api/submit-answer", json={
                    "sessionId": session_id,
                    "questionId": q["id"],
                    "answer": "dummy" # This will likely be wrong but tests the adaptive logic
                })
                print(f"Submission Response: {response.json()}")

            print("\nPython Verification Complete!")

        except Exception as e:
            print(f"Verification Error: {e}")

if __name__ == "__main__":
    run_verification()
