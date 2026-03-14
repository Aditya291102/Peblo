import fitz
import re

def extract_text_from_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    full_text = []
    for page in doc:
        text = page.get_text()
        full_text.append(text)
    
    combined_text = "\n".join(full_text)
    # Strip extra whitespace and blank lines
    combined_text = re.sub(r'\n\s*\n', '\n', combined_text)
    combined_text = re.sub(r' +', ' ', combined_text).strip()
    return combined_text

def chunk_text(text: str, chunk_size: int = 500) -> list[str]:
    # Split on sentence boundaries where possible (split on ". ")
    sentences = re.split(r'(?<=\. )', text)
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            current_chunk += sentence
            
    if current_chunk:
        chunks.append(current_chunk.strip())
        
    return chunks

def infer_metadata(filename: str) -> dict:
    # Pattern: peblo_pdf_grade{N}_{subject}_{topic}.pdf
    # Example: peblo_pdf_grade4_english_grammar.pdf
    match = re.match(r'peblo_pdf_grade(\d+)_([a-zA-Z0-9]+)_([a-zA-Z0-9_]+)\.pdf', filename, re.IGNORECASE)
    if match:
        grade = int(match.group(1))
        subject = match.group(2).replace('_', ' ').title()
        topic = match.group(3).replace('_', ' ').title()
        return {"grade": grade, "subject": subject, "topic": topic}
    
    return {"grade": None, "subject": None, "topic": None}
