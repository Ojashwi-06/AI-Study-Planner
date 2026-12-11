from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import date
from math import isfinite
from planner.parser import extract_text_from_pdf
from planner.topic_extractor import extract_topics
from planner.difficulty_estimator import estimate_difficulty
from planner.ai_scheduler import generate_ai_plan

app = FastAPI(title="AI Study Planner")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

@app.post("/generate-ai-plan")
def generate_ai_plan_api(file: UploadFile = File(...),
                         exam_date: date = Form(...), daily_hours: float = Form(...)):
    if not 1 <= (exam_date - date.today()).days <= 365:
        raise HTTPException(422, "Exam date must be 1 to 365 days in the future.")
    if not isfinite(daily_hours) or not 1 <= daily_hours <= 12:
        raise HTTPException(422, "Daily study hours must be between 1 and 12.")
    if file.file.read(5) != b"%PDF-":
        raise HTTPException(415, "Please upload a valid PDF.")
    file.file.seek(0, 2)
    if file.file.tell() > 10 * 1024 * 1024:
        raise HTTPException(413, "PDF must be at most 10 MB.")
    file.file.seek(0)
    try:
        text = extract_text_from_pdf(file.file)
    except Exception:
        raise HTTPException(422, "Unable to read this PDF.")
    if not text.strip():
        raise HTTPException(422, "No readable text found in PDF.")
    topics = [{"subject": "General", "topic": t, "difficulty": estimate_difficulty(t)}
              for t in extract_topics(text)]
    try:
        result = generate_ai_plan(topics, exam_date, daily_hours)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return {"status": "success", "topics_detected": len(topics), **result}
