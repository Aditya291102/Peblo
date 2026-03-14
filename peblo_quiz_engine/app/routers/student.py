from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas import SubmitAnswerRequest, SubmitAnswerResponse, StudentProfileResponse
from ..models import QuizQuestion, StudentAnswer, StudentProfile
from ..services.adaptive import update_difficulty

router = APIRouter()

@router.post("/submit-answer", response_model=SubmitAnswerResponse)
def submit_answer(req: SubmitAnswerRequest, db: Session = Depends(get_db)):
    question = db.query(QuizQuestion).filter(QuizQuestion.id == req.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
        
    is_correct = req.selected_answer.strip().lower() == question.answer.strip().lower()
    
    # Get current difficulty for the record
    profile = db.query(StudentProfile).filter(StudentProfile.student_id == req.student_id).first()
    current_diff = profile.current_difficulty.value if profile else "easy"
    
    answer_record = StudentAnswer(
        student_id=req.student_id,
        question_id=req.question_id,
        selected_answer=req.selected_answer,
        is_correct=is_correct,
        difficulty_at_time=current_diff
    )
    db.add(answer_record)
    db.commit()
    
    # Update adaptive difficulty
    new_difficulty = update_difficulty(req.student_id, is_correct, db)
    
    return SubmitAnswerResponse(
        is_correct=is_correct,
        correct_answer=question.answer,
        new_difficulty=new_difficulty,
        student_id=req.student_id
    )

@router.get("/student/{student_id}", response_model=StudentProfileResponse)
def get_student_profile(student_id: str, db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.student_id == student_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Student profile not found")
        
    return profile
