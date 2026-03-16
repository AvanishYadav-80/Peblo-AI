# Peblo AI Challenge - Sample Outputs

## 1. Database Schema
```sql
CREATE TABLE documents (
	id VARCHAR NOT NULL, 
	filename VARCHAR, 
	upload_date DATETIME, 
	status VARCHAR, 
	PRIMARY KEY (id)
);
CREATE TABLE sessions (
	id VARCHAR NOT NULL, 
	current_difficulty INTEGER, 
	start_time DATETIME, 
	PRIMARY KEY (id)
);
CREATE TABLE chunks (
	id VARCHAR NOT NULL, 
	document_id VARCHAR, 
	content TEXT, 
	chunk_index INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(document_id) REFERENCES documents (id)
);
CREATE TABLE questions (
	id VARCHAR NOT NULL, 
	chunk_id VARCHAR, 
	document_id VARCHAR, 
	type VARCHAR, 
	question_text TEXT, 
	options TEXT, 
	correct_answer VARCHAR, 
	difficulty INTEGER, 
	embedding TEXT, 
	PRIMARY KEY (id), 
	FOREIGN KEY(chunk_id) REFERENCES chunks (id), 
	FOREIGN KEY(document_id) REFERENCES documents (id)
);
CREATE TABLE answers (
	id VARCHAR NOT NULL, 
	session_id VARCHAR, 
	question_id VARCHAR, 
	student_answer TEXT, 
	is_correct BOOLEAN, 
	timestamp DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(session_id) REFERENCES sessions (id), 
	FOREIGN KEY(question_id) REFERENCES questions (id)
);
```

## 2. Extracted JSON Content (Chunk Sample)
```json
{
  "id": "108914ca-1a68-4eb3-9bc7-0ac786ed92ae",
  "document_id": "101bfe70-77ef-45ba-b62c-533c52fe4264",
  "content": "Peblo Sample Content \u2013 Grade 4 English Topic: Grammar and Vocabulary 1. (MCQ) Choose the correct plural of 'child'. A. Childs B. Children C. Childes D. Child Answer: Children 2. (True/False) A noun is...",
  "chunk_index": 0
}
```

## 3. Generated Quiz Questions
```json
[
  {
    "id": "357aded4-ca92-4323-bc64-9c5aec594109",
    "question_text": "An adjective describes a noun.",
    "options": null,
    "correct_answer": "True",
    "difficulty": 1
  },
  {
    "id": "fb8a6366-89e6-4c9a-a2b3-650c78ad12fd",
    "question_text": "Verbs describe actions.",
    "options": null,
    "correct_answer": "True",
    "difficulty": 1
  },
  {
    "id": "0d023df9-c22b-4316-aa5a-55b698625be3",
    "question_text": "A noun is the name of a person, place, animal, or thing.",
    "options": null,
    "correct_answer": "True",
    "difficulty": 1
  }
]
```

## 4. Example API Response (GET /api/quiz)
```json
{
  "sessionId": "5629c32a-3f6e-4e01-97f5-6b419b7d71c7",
  "documentId": "101bfe70-77ef-45ba-b62c-533c52fe4264",
  "difficulty": 1,
  "questions": [
    {
      "id": "357aded4-ca92-4323-bc64-9c5aec594109",
      "question_text": "An adjective describes a noun.",
      "options": null,
      "correct_answer": "True",
      "difficulty": 1
    },
    {
      "id": "fb8a6366-89e6-4c9a-a2b3-650c78ad12fd",
      "question_text": "Verbs describe actions.",
      "options": null,
      "correct_answer": "True",
      "difficulty": 1
    }
  ]
}
```
