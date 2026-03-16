# Peblo AI Backend - Personalized Learning Platform

Peblo AI is an AI-powered personalized learning platform for children. This backend focuses on ingesting educational PDFs, chunking content, and generating adaptive quizzes that respond to a child's performance.

## 🚀 Key Features

- **AI-Powered Quiz Generation**: Context-aware questions generated using Google Gemini.
- **Adaptive Learning**: Difficulty levels adjust based on user performance.
- **Robust AI Integration**: Multi-model fallback system (1.5-flash, 2.0-flash) with specialized error handling for rate limits (Quota-resilient).
- **Vector Search & Duplicate Detection**: Uses text embeddings to ensure quiz variety and prevent duplicate questions.
- **Content Quality Control**: Automated validation and evaluation of generated questions.
- **Voice Feedback**: Integrated TTS (Text-to-Speech) for high engagement.

## 🏗️ Architecture & System Design

The project follows a modular, service-oriented architecture:

- **FastAPI Layer (`main.py`)**: Handles routing, request validation, and API lifecycle.
- **Service Layer (`services/`)**:
  - `llm_service.py`: Gemini integration, fallback logic, and prompt engineering.
  - `embedding_service.py`: Vector embeddings and similarity detection.
  - `pdf_service.py`: PDF parsing and semantic chunking.
  - `tts_service.py`: Voice feedback generation.
- **Data Layer (`database_setup.py`)**: SQLAlchemy with SQLite for reliable, zero-setup storage.

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.11+
- Google Gemini API Key

### Installation
1. **Clone the repository** and navigate to the project directory.
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment**:
   Create a `.env` file based on `.env.example`:
   ```env
   LLM_API_KEY=your_actual_key_here
   DATABASE_URL=sqlite:///./peblo.db
   ```

### Running the Backend
1. **Start the server**:
   ```bash
   python main.py
   ```
   The backend will now be running at `http://localhost:8000`.

### How to Test Endpoints
You can use `curl` or tools like Postman to test individual endpoints:

1. **Ingest PDF**:
   ```bash
   curl -X POST -F "pdf=@/path/to/your/pdf" http://127.0.0.1:8000/api/ingest
   ```

2. **Generate Quiz**:
   ```bash
   curl -X POST -H "Content-Type: application/json" -d '{"documentId": "YOUR_DOC_ID"}' http://127.0.0.1:8000/api/generate-quiz
   ```

3. **Get Quiz**:
   ```bash
   curl http://127.0.0.1:8000/api/quiz
   ```

4. **Submit Answer**:
   ```bash
   curl -X POST -H "Content-Type: application/json" -d '{"sessionId": "UUID", "questionId": "UUID", "answer": "text"}' http://127.0.0.1:8000/api/submit-answer
   ```

For an automated end-to-end test, run:
```bash
python tests/verify_py.py
```

## 🐳 Docker Deployment
The project is container-ready. To build and run:
```bash
docker build -t peblo-ai .
docker run -p 8000:8000 --env-file .env peblo-ai
```

## 📊 Data Model
The schema is designed for extensibility:
- `Document`: Metadata for uploaded PDFs.
- `Chunk`: Granular sections of text for precise AI context.
- `Question`: JSON document with vector embeddings for similarity detection.
- `Session`: Tracks adaptive journeys and difficulty states.