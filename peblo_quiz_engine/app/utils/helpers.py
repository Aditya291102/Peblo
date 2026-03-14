from sqlalchemy.orm import Session
from ..models import SourceDocument, ContentChunk, QuizQuestion

def generate_source_id(db: Session) -> str:
    count = db.query(SourceDocument).count()
    return f"SRC_{count+1:03d}"

def generate_chunk_id(source_id: str, chunk_index: int) -> str:
    return f"{source_id}_CH_{chunk_index:02d}"

def generate_question_id(db: Session) -> str:
    count = db.query(QuizQuestion).count()
    return f"Q_{count+1:03d}"
