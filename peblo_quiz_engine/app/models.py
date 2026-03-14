from sqlalchemy import Column, String, Integer, Text, Boolean, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base

class QuestionType(str, enum.Enum):
    MCQ = "MCQ"
    TRUE_FALSE = "TRUE_FALSE"
    FILL_BLANK = "FILL_BLANK"

class DifficultyLevel(str, enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class SourceDocument(Base):
    __tablename__ = "source_documents"
    id = Column(String, primary_key=True, index=True)
    filename = Column(String)
    grade = Column(Integer)
    subject = Column(String)
    topic = Column(String)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    chunks = relationship("ContentChunk", back_populates="source", cascade="all, delete-orphan")

class ContentChunk(Base):
    __tablename__ = "content_chunks"
    id = Column(String, primary_key=True, index=True)
    source_id = Column(String, ForeignKey("source_documents.id"))
    text = Column(Text)
    chunk_index = Column(Integer)
    source = relationship("SourceDocument", back_populates="chunks")
    questions = relationship("QuizQuestion", back_populates="chunk", cascade="all, delete-orphan")

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    id = Column(String, primary_key=True, index=True)
    source_chunk_id = Column(String, ForeignKey("content_chunks.id"))
    question = Column(Text)
    type = Column(Enum(QuestionType))
    options = Column(JSON, nullable=True) # JSON list or null
    answer = Column(String)
    difficulty = Column(Enum(DifficultyLevel))
    created_at = Column(DateTime, default=datetime.utcnow)
    chunk = relationship("ContentChunk", back_populates="questions")

class StudentAnswer(Base):
    __tablename__ = "student_answers"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id = Column(String, index=True)
    question_id = Column(String, ForeignKey("quiz_questions.id"))
    selected_answer = Column(String)
    is_correct = Column(Boolean)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    difficulty_at_time = Column(String)

class StudentProfile(Base):
    __tablename__ = "student_profiles"
    student_id = Column(String, primary_key=True, index=True)
    current_difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.easy)
    total_correct = Column(Integer, default=0)
    total_answered = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
