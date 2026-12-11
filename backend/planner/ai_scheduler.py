from collections import deque
from datetime import date, timedelta
from math import isfinite

DIFFICULTY_MINUTES = {"easy": 120, "medium": 180, "hard": 240}


def generate_ai_plan(topics, exam_date, daily_hours, *, start_date=None):
    today = start_date or date.today()
    days = (exam_date - today).days
    if not 1 <= days <= 365:
        raise ValueError("Exam date must be 1 to 365 days in the future.")
    if not isfinite(daily_hours) or not 1 <= daily_hours <= 12:
        raise ValueError("Daily study hours must be between 1 and 12.")
    if not topics:
        raise ValueError("No study topics were detected.")
    daily = int(daily_hours * 60)
    capacity = days * daily
    ordered = sorted(topics, key=lambda t: -DIFFICULTY_MINUTES[t["difficulty"]])
    queue = deque(dict(t, remaining=DIFFICULTY_MINUTES[t["difficulty"]]) for t in ordered)
    required = sum(t["remaining"] for t in queue)
    revision_budget = min(capacity // 5, max(0, capacity - required))
    plan = []
    completed = []
    studied = revised = revision_index = 0

    def session(day, topic, minutes, kind):
        plan.append({"date": day.isoformat(), "subject": topic["subject"],
                     "topic": topic["topic"], "difficulty": topic["difficulty"],
                     "minutes": minutes, "hours": round(minutes / 60, 2), "type": kind})

    for offset in range(days):
        day = today + timedelta(days=offset)
        remaining = daily
        while remaining and queue:
            topic = queue[0]
            used = min(remaining, topic["remaining"])
            session(day, topic, used, "study")
            studied += used
            remaining -= used
            topic["remaining"] -= used
            if not topic["remaining"]:
                completed.append(queue.popleft())
        while remaining and completed and revised < revision_budget:
            topic = completed[revision_index % len(completed)]
            used = min(remaining, 30, revision_budget - revised)
            session(day, topic, used, "revision")
            revised += used
            remaining -= used
            revision_index += 1

    return {"plan": plan, "summary": {
        "available_minutes": capacity, "required_study_minutes": required,
        "scheduled_study_minutes": studied, "revision_minutes": revised,
        "unscheduled_minutes": required - studied,
        "coverage_percent": round(100 * studied / required, 1),
        "fully_scheduled_topics": len(completed), "total_topics": len(topics),
        "unused_minutes": capacity - studied - revised},
        "unscheduled_topics": [
            {"subject": t["subject"], "topic": t["topic"],
             "difficulty": t["difficulty"], "remaining_minutes": t["remaining"]}
            for t in queue]}
