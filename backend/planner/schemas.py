from pydantic import BaseModel
from typing import List
from datetime import date

class topic(BaseModel):
    name: str
    difficulty: str
    hour: float

class subject(BaseModel):
    name: str
    topics: List[topic]

class StudyPlanRequest(BaseModel):
    exam_date:date
    daily_hours:float
    subjects: List[subject]

class misseddailyhours(BaseModel):
    missed_date: List[date]
    