from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
from datetime import date
from planner.parser import extract_text_from_pdf
from planner.topic_extractor import extract_structured_topics
from planner.difficulty_estimator import estimate_difficulty
from planner.ai_scheduler import generate_ai_plan

app = FastAPI(title="AI Study Planner")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

class Topic(BaseModel):
    subject: str = Field(min_length=1, max_length=200)
    topic: str = Field(min_length=1, max_length=500)
    difficulty: Literal["easy", "medium", "hard"]

    estimated_minutes: int | None = Field(default=None, ge=15, le=1440)
    priority: Literal["low", "medium", "high"] = "medium"

class PlanRequest(BaseModel):
    topics: list[Topic] = Field(min_length=1, max_length=500)
    exam_date: date
    daily_hours: float
    weekly_minutes: list[int] | None = Field(default=None, min_length=7, max_length=7)

def read_topics(file):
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
    topics = [dict(t, difficulty=estimate_difficulty(t["topic"]))
              for t in extract_structured_topics(text)]
    if not topics:
        raise HTTPException(422, "No study topics were detected.")
    if len(topics) > 500:
        raise HTTPException(422, "Too many topics. Please upload a smaller syllabus.")
    return topics

def build_plan(topics, exam_date, daily_hours, weekly_minutes=None):
    try:
        result = generate_ai_plan(topics, exam_date, daily_hours, weekly_minutes=weekly_minutes)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return {"status": "success", "topics_detected": len(topics), **result}

@app.post("/extract-topics")
def extract_topics_api(file: UploadFile = File(...)):
    topics = read_topics(file)
    return {"status": "success", "topics_detected": len(topics), "topics": topics}

@app.post("/generate-custom-plan")
def generate_custom_plan(request: PlanRequest):
    return build_plan([t.model_dump() for t in request.topics],
                      request.exam_date, request.daily_hours, request.weekly_minutes)

@app.post("/generate-ai-plan")
def generate_ai_plan_api(file: UploadFile = File(...),
                         exam_date: date = Form(...), daily_hours: float = Form(...)):
    return build_plan(read_topics(file), exam_date, daily_hours)


from planner.ai_scheduler import topic_minutes

class ProgressTopic(Topic):
    topic_id: str = Field(min_length=1, max_length=100)
    completed_minutes: int = Field(default=0, ge=0)

class RescheduleRequest(PlanRequest):
    topics: list[ProgressTopic] = Field(min_length=1, max_length=500)

@app.post("/reschedule-plan")
def reschedule_plan(request: RescheduleRequest):
    topics = [t.model_dump() for t in request.topics]
    if len({t["topic_id"] for t in topics}) != len(topics):
        raise HTTPException(422, "Topic IDs must be unique.")
    for t in topics:
        if t["completed_minutes"] > topic_minutes(t):
            raise HTTPException(422, "Completed minutes exceed topic workload.")
    result = build_plan(topics, request.exam_date, request.daily_hours, request.weekly_minutes)
    total = sum(topic_minutes(t) for t in topics)
    done = sum(t["completed_minutes"] for t in topics)
    result["progress"] = {"total_study_minutes": total, "completed_minutes": done,
                          "remaining_minutes": total - done,
                          "actual_coverage_percent": round(100 * done / total, 1)}
    return result


from planner.semester_scheduler import generate_semester_plan

class SemesterTopic(ProgressTopic):
    subject_id: str = Field(min_length=1, max_length=100)
    exam_date: date

class SemesterRequest(BaseModel):
    topics: list[SemesterTopic] = Field(min_length=1, max_length=2000)
    weekly_minutes: list[int] = Field(min_length=7, max_length=7)

@app.post("/generate-semester-plan")
def semester_plan(request: SemesterRequest):
    topics = [t.model_dump() for t in request.topics]
    if len({(t["subject_id"], t["topic_id"]) for t in topics}) != len(topics):
        raise HTTPException(422, "Duplicate topic IDs within a subject.")
    try:
        return generate_semester_plan(topics, request.weekly_minutes)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
