import os
import json
import logging
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Note: In production you would probably want to instantiate this dynamically 
# or ensure api_key is always available at runtime
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_questions_for_chunk(chunk_text: str, chunk_id: str, num_questions: int = 3) -> list[dict]:
    prompt = f"""
Read the educational text below and generate exactly {num_questions} quiz questions.
Include a mix of: 1 MCQ, 1 True/False, 1 Fill-in-the-blank (if num_questions=3).
Return ONLY a JSON array, no extra text.
Each question object must follow this exact structure:
{{
  "question": "...",
  "type": "MCQ" | "TRUE_FALSE" | "FILL_BLANK",
  "options": ["A", "B", "C", "D"] or ["True", "False"] or null,
  "answer": "...",
  "difficulty": "easy" | "medium" | "hard"
}}

Text:
{chunk_text}
"""
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction="You are an expert educational content creator for K-8 students. Generate quiz questions that are age-appropriate, clear, and directly based on the given text. Respond only with a valid JSON array. No markdown, no explanation.",
                temperature=0.7,
                response_mime_type="application/json",
            ),
        )
        
        response_text = response.text
        # Clean up response_text if it contains markdown code blocks
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
            
        questions = json.loads(response_text)
        if isinstance(questions, list):
            return questions
        return []
    except Exception as e:
        logger.error(f"Error generating questions for chunk {chunk_id}: {e}")
        return []
