from pydantic import BaseModel
from typing import List, Optional, Any
from datetime import datetime
from .models import QuestionType, DifficultyLevel

class IngestResponse(BaseModel):
    source_id: str
    filename: str
    grade: Optional[int]
    subject: Optional[str]
    topic: Optional[str]
    chunks_created: int

class GenerateQuizRequest(BaseModel):
    source_id: Optional[str] = None
    topic: Optional[str] = None
    num_questions_per_chunk: int = 3

class GenerateQuizResponse(BaseModel):
    questions_generated: int
    source_id: Optional[str]

class QuizQuestionResponse(BaseModel):
    id: str
    question: str
    type: QuestionType
    options: Optional[List[str]]
    answer: str
    difficulty: DifficultyLevel

    class Config:
        from_attributes = True

class SubmitAnswerRequest(BaseModel):
    student_id: str
    question_id: str
    selected_answer: str

class SubmitAnswerResponse(BaseModel):
    is_correct: bool
    correct_answer: str
    new_difficulty: str
    student_id: str

class StudentProfileResponse(BaseModel):
    student_id: str
    current_difficulty: DifficultyLevel
    total_correct: int
    total_answered: int
    last_updated: datetime

    class Config:
        from_attributes = True
