from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from datetime import date
from planner.parser import extract_text_from_pdf
from planner.topic_extractor import extract_topics
from planner.difficulty_estimator import estimate_difficulty
from planner.ai_scheduler import generate_ai_plan

app = FastAPI(title="AI Study Planner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/generate-ai-plan")
async def generate_ai_plan_api(
    file: UploadFile = File(...),
    exam_date: str = Form(...),
    daily_hours: float = Form(...)
):
    text = extract_text_from_pdf(file.file)
    raw_topics = extract_topics(text)

    structured_topics = []
    for t in raw_topics:
        structured_topics.append({
            "subject": "General",
            "topic": t,
            "difficulty": estimate_difficulty(t)
        })

    plan = generate_ai_plan(structured_topics, date.fromisoformat(exam_date), float(daily_hours))

    return {
        "status": "success",
        "topics_detected": len(structured_topics),
        "plan": plan
    }
