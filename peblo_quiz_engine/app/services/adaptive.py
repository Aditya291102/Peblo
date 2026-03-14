from sqlalchemy.orm import Session
from ..models import StudentProfile, StudentAnswer, DifficultyLevel

def update_difficulty(student_id: str, is_correct: bool, db: Session) -> str:
    profile = db.query(StudentProfile).filter(StudentProfile.student_id == student_id).first()
    if not profile:
        profile = StudentProfile(student_id=student_id, current_difficulty=DifficultyLevel.easy)
        db.add(profile)
        db.commit()
        db.refresh(profile)

    profile.total_answered += 1
    if is_correct:
        profile.total_correct += 1

    # Fetch recent answers
    limit = 3 if is_correct else 2
    recent_answers = db.query(StudentAnswer).filter(
        StudentAnswer.student_id == student_id
    ).order_by(StudentAnswer.submitted_at.desc()).limit(limit).all()

    new_difficulty = profile.current_difficulty

    if is_correct:
        # If the last 3 answers (including current) were all correct
        if len(recent_answers) == 3 and all(ans.is_correct for ans in recent_answers):
            if profile.current_difficulty == DifficultyLevel.easy:
                new_difficulty = DifficultyLevel.medium
            elif profile.current_difficulty == DifficultyLevel.medium:
                new_difficulty = DifficultyLevel.hard
    else:
        # If the last 2 answers were both wrong
        if len(recent_answers) == 2 and all(not ans.is_correct for ans in recent_answers):
            if profile.current_difficulty == DifficultyLevel.hard:
                new_difficulty = DifficultyLevel.medium
            elif profile.current_difficulty == DifficultyLevel.medium:
                new_difficulty = DifficultyLevel.easy
                
    profile.current_difficulty = new_difficulty
    db.commit()
    return new_difficulty.value
