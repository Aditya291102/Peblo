from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..schemas import GenerateQuizRequest, GenerateQuizResponse, QuizQuestionResponse
from ..models import ContentChunk, QuizQuestion, SourceDocument
from ..services.llm_service import generate_questions_for_chunk
from ..utils.helpers import generate_question_id
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/generate-quiz", response_model=GenerateQuizResponse)
def generate_quiz(req: GenerateQuizRequest, db: Session = Depends(get_db)):
    query = db.query(ContentChunk).join(SourceDocument)
    
    if req.source_id:
        query = query.filter(ContentChunk.source_id == req.source_id)
    if req.topic:
        query = query.filter(SourceDocument.topic == req.topic)
        
    chunks = query.all()
    if not chunks:
        raise HTTPException(status_code=404, detail="No content chunks found matching criteria")
        
    total_generated = 0
    
    for chunk in chunks:
        questions_data = generate_questions_for_chunk(chunk.text, chunk.id, req.num_questions_per_chunk)
        for q_data in questions_data:
            q_id = generate_question_id(db)
            db_question = QuizQuestion(
                id=q_id,
                source_chunk_id=chunk.id,
                question=q_data.get("question"),
                type=q_data.get("type"),
                options=q_data.get("options"),
                answer=str(q_data.get("answer")),
                difficulty=q_data.get("difficulty", "medium").lower()
            )
            db.add(db_question)
            db.flush()
            total_generated += 1
            
    db.commit()
    return GenerateQuizResponse(
        questions_generated=total_generated,
        source_id=req.source_id
    )

@router.get("/quiz", response_model=List[QuizQuestionResponse])
def get_quiz(
    topic: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    limit: int = Query(10),
    db: Session = Depends(get_db)
):
    query = db.query(QuizQuestion)
    
    if topic:
        query = query.join(ContentChunk).join(SourceDocument).filter(SourceDocument.topic == topic)
    if difficulty:
        query = query.filter(QuizQuestion.difficulty == difficulty.lower())
        
    questions = query.limit(limit).all()
    return questions
