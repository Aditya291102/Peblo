# Peblo Quiz Engine

Peblo Quiz Engine is a FastAPI-based backend system that ingests PDF educational content, extracts and chunks text, and uses the Anthropic Claude API to generate adaptive educational quizzes. It manages student answers and adjusts the difficulty of subsequent questions based on their performance.

## Architecture Diagram

```mermaid
graph TD
    User-->|Uploads PDF|Ingest[/api/v1/ingest]
    Ingest-->|Extract Text|PDFExtractor[pdf_extractor.py]
    PDFExtractor-->|Chunks|DB[(SQLite Database)]
    User-->|Requests Quiz|QuizGen[/api/v1/generate-quiz]
    QuizGen-->|Generate|LLM[llm_service.py - Claude API]
    LLM-->|Save Questions|DB
    User-->|Answers|Submit[/api/v1/submit-answer]
    Submit-->|Check|DB
    Submit-->|Update Difficulty|Adaptive[adaptive.py]
    Adaptive-->|Save Profile|DB
```

## Setup Instructions

1. Clone repo
2. Create virtualenv: 
   ```bash
   python -m venv .venv 
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and add your Anthropic API key.
5. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Endpoints and Examples

### 1. Ingest a PDF
Extracts text from a PDF, chunks it, and saves it to the database.

```bash
curl -X POST http://localhost:8000/api/v1/ingest \
  -F "file=@pdfs/peblo_pdf_grade4_english_grammar.pdf"
```
**Sample Response:**
```json
{
  "source_id": "SRC_001",
  "filename": "peblo_pdf_grade4_english_grammar.pdf",
  "grade": 4,
  "subject": "English",
  "topic": "Grammar",
  "chunks_created": 12
}
```

### 2. Generate Quiz Questions
Uses Claude to generate quiz questions from ingested content.

```bash
curl -X POST http://localhost:8000/api/v1/generate-quiz \
  -H "Content-Type: application/json" \
  -d '{"source_id": "SRC_001", "num_questions_per_chunk": 3}'
```
**Sample Response:**
```json
{
  "questions_generated": 36,
  "source_id": "SRC_001"
}
```

### 3. Get Quiz Questions
Retrieve generated questions.

```bash
curl "http://localhost:8000/api/v1/quiz?topic=Grammar&difficulty=easy&limit=5"
```
**Sample Response:**
```json
[
  {
    "id": "Q_001",
    "question": "What is a noun?",
    "type": "MCQ",
    "options": ["A person, place, or thing", "An action", "A description", "A joining word"],
    "answer": "A person, place, or thing",
    "difficulty": "easy"
  }
]
```

### 4. Submit an Answer
Submit a student's answer and adjust their difficulty level.

```bash
curl -X POST http://localhost:8000/api/v1/submit-answer \
  -H "Content-Type: application/json" \
  -d '{"student_id": "S001", "question_id": "Q_001", "selected_answer": "A person, place, or thing"}'
```
**Sample Response:**
```json
{
  "is_correct": true,
  "correct_answer": "A person, place, or thing",
  "new_difficulty": "medium",
  "student_id": "S001"
}
```

### 5. Check Student Profile
Retrieve student progress and current difficulty level.

```bash
curl http://localhost:8000/api/v1/student/S001
```
**Sample Response:**
```json
{
  "student_id": "S001",
  "current_difficulty": "medium",
  "total_correct": 1,
  "total_answered": 1,
  "last_updated": "2025-05-14T10:00:00Z"
}
```

## Adaptive Difficulty

The adaptive difficulty system automatically adjusts the difficulty of questions served to a student based on their recent performance:
- **Upgrade (e.g., easy → medium):** If the student answers the last 3 questions correctly.
- **Downgrade (e.g., hard → medium):** If the student answers the last 2 questions incorrectly.

## Database Schema Summary
- **SourceDocument**: Stores ingested PDF metadata.
- **ContentChunk**: Stores text chunks from documents.
- **QuizQuestion**: Stores generated questions linking back to a chunk.
- **StudentAnswer**: Logs individual student answers to questions.
- **StudentProfile**: Tracks overall student progress and current difficulty tier.
