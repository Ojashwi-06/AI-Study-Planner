from datetime import date, timedelta
import math

DIFFICULTY_WEIGHT = {
    "easy": 1,
    "medium": 1.5,
    "hard": 2
}

def generate_plan(data):
    today = date.today()
    total_days = (data.exam_date - today).days

    if total_days <= 0:
        return {"error": "Exam date must be in the future"}

    revision_days = math.ceil(total_days * 0.2)
    study_days = total_days - revision_days

    weighted_topics = []

    for subject in data.subjects:
        for topic in subject.topics:
            weight = DIFFICULTY_WEIGHT.get(topic.difficulty.lower(), 1)
            weighted_topics.append({
                "subject": subject.name,
                "topic": topic.name,
                "remaining_hours": topic.hour * weight
            })

    plan = []
    current_day = today

    for _ in range(study_days):
        capacity = data.daily_hours

        while capacity > 0 and weighted_topics:
            t = weighted_topics[0]
            used = min(capacity, t["remaining_hours"])

            plan.append({
                "date": current_day.isoformat(),   # ✅ JSON safe
                "subject": t["subject"],
                "topic": t["topic"],
                "hours": round(used, 1)
            })

            t["remaining_hours"] -= used
            capacity -= used

            if t["remaining_hours"] <= 0:
                weighted_topics.pop(0)

        current_day += timedelta(days=1)

    return plan

