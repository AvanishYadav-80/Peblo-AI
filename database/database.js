const Database = require('better-sqlite3');
const path = require('path');

const db = new Database(path.join(__dirname, 'peblo.db'));

// Create Tables
db.exec(`
  CREATE TABLE IF NOT EXISTS Documents (
    id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'pending'
  );

  CREATE TABLE IF NOT EXISTS Chunks (
    id TEXT PRIMARY KEY,
    document_id TEXT,
    content TEXT NOT NULL,
    chunk_index INTEGER,
    FOREIGN KEY (document_id) REFERENCES Documents(id)
  );

  CREATE TABLE IF NOT EXISTS Questions (
    id TEXT PRIMARY KEY,
    chunk_id TEXT,
    document_id TEXT,
    type TEXT NOT NULL, -- 'mcq', 'tf', 'fib'
    question_text TEXT NOT NULL,
    options TEXT, -- JSON string for MCQ
    correct_answer TEXT NOT NULL,
    difficulty INTEGER NOT NULL, -- 1 to 5
    FOREIGN KEY (chunk_id) REFERENCES Chunks(id),
    FOREIGN KEY (document_id) REFERENCES Documents(id)
  );

  CREATE TABLE IF NOT EXISTS Sessions (
    id TEXT PRIMARY KEY,
    current_difficulty INTEGER DEFAULT 1,
    start_time DATETIME DEFAULT CURRENT_TIMESTAMP
  );

  CREATE TABLE IF NOT EXISTS Answers (
    id TEXT PRIMARY KEY,
    session_id TEXT,
    question_id TEXT,
    student_answer TEXT,
    is_correct BOOLEAN,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES Sessions(id),
    FOREIGN KEY (question_id) REFERENCES Questions(id)
  );
`);

module.exports = db;
