from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import os
import aiofiles
from ..database import get_db
from ..schemas import IngestResponse
from ..models import SourceDocument, ContentChunk
from ..services.pdf_extractor import extract_text_from_pdf, chunk_text, infer_metadata
from ..utils.helpers import generate_source_id, generate_chunk_id
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

os.makedirs("pdfs", exist_ok=True)

@router.post("/ingest", response_model=IngestResponse)
async def ingest_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
    file_path = os.path.join("pdfs", file.filename)
    try:
        async with aiofiles.open(file_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
            
        text = extract_text_from_pdf(file_path)
        metadata = infer_metadata(file.filename)
        
        source_id = generate_source_id(db)
        doc = SourceDocument(
            id=source_id,
            filename=file.filename,
            grade=metadata.get("grade"),
            subject=metadata.get("subject"),
            topic=metadata.get("topic")
        )
        db.add(doc)
        db.flush()
        
        chunks = chunk_text(text)
        for i, chunk_txt in enumerate(chunks, 1):
            chunk_id = generate_chunk_id(source_id, i)
            chunk = ContentChunk(
                id=chunk_id,
                source_id=source_id,
                text=chunk_txt,
                chunk_index=i
            )
            db.add(chunk)
            
        db.commit()
        
        return IngestResponse(
            source_id=source_id,
            filename=file.filename,
            grade=metadata.get("grade"),
            subject=metadata.get("subject"),
            topic=metadata.get("topic"),
            chunks_created=len(chunks)
        )
        
    except Exception as e:
        logger.error(f"Error during ingestion: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
