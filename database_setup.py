import os
from sqlalchemy import create_engine, Column, String, Integer, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base
import datetime
import uuid
from dotenv import load_dotenv

load_dotenv()

# Use environment variable for DB URL with SQLite fallback
# Default: sqlite:///./peblo.db
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./peblo.db")

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String)
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, default="pending")
    chunks = relationship("Chunk", back_populates="document")
    questions = relationship("Question", back_populates="document")

class Chunk(Base):
    __tablename__ = "chunks"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String, ForeignKey("documents.id"))
    content = Column(Text)
    chunk_index = Column(Integer)
    document = relationship("Document", back_populates="chunks")
    questions = relationship("Question", back_populates="chunk")

class Question(Base):
    __tablename__ = "questions"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    chunk_id = Column(String, ForeignKey("chunks.id"))
    document_id = Column(String, ForeignKey("documents.id"))
    type = Column(String) # 'mcq', 'tf', 'fib'
    question_text = Column(Text)
    options = Column(Text) # JSON string
    correct_answer = Column(String)
    difficulty = Column(Integer) # 1 to 5
    embedding = Column(Text) # JSON string representation of vector
    document = relationship("Document", back_populates="questions")
    chunk = relationship("Chunk", back_populates="questions")

class UserSession(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    current_difficulty = Column(Integer, default=1)
    start_time = Column(DateTime, default=datetime.datetime.utcnow)

class Answer(Base):
    __tablename__ = "answers"
    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.id"))
    question_id = Column(String, ForeignKey("questions.id"))
    student_answer = Column(Text)
    is_correct = Column(Boolean)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    init_db()
