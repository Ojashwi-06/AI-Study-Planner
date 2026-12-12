from collections import deque
from datetime import date, timedelta
from math import isfinite
from uuid import uuid4

DIFFICULTY_MINUTES = {"easy": 120, "medium": 180, "hard": 240}


def topic_minutes(topic):
    return topic.get("estimated_minutes") or DIFFICULTY_MINUTES[topic["difficulty"]]


def generate_ai_plan(topics, exam_date, daily_hours, *, start_date=None, weekly_minutes=None):
    today = start_date or date.today()
    days = (exam_date - today).days
    if not 1 <= days <= 365:
        raise ValueError("Exam date must be 1 to 365 days in the future.")
    if not isfinite(daily_hours) or not 1 <= daily_hours <= 12:
        raise ValueError("Daily study hours must be between 1 and 12.")
    if not topics:
        raise ValueError("No study topics were detected.")
    daily = int(daily_hours * 60)
    if weekly_minutes is not None and (len(weekly_minutes) != 7 or any(type(v) is not int or not 0 <= v <= 720 for v in weekly_minutes) or not any(weekly_minutes)):
        raise ValueError("Provide seven daily minute values (0–720), with some study time.")
    def day_capacity(day):
        return daily if weekly_minutes is None else weekly_minutes[day.weekday()]
    capacity = sum(day_capacity(today + timedelta(days=i)) for i in range(days))
    topics = [dict(t, topic_id=t.get("topic_id") or uuid4().hex) for t in topics]
    ordered = sorted(topics, key=lambda t: (-{"high": 3, "medium": 2, "low": 1}[t.get("priority", "medium")], -DIFFICULTY_MINUTES[t["difficulty"]]))
    queue = deque(dict(t, remaining=topic_minutes(t) - t.get("completed_minutes", 0)) for t in ordered)
    completed = [t for t in queue if not t["remaining"]]
    queue = deque(t for t in queue if t["remaining"])
    required = sum(t["remaining"] for t in queue)
    revision_budget = min(capacity // 5, max(0, capacity - required))
    plan = []
    studied = revised = revision_index = 0

    def session(day, topic, minutes, kind):
        plan.append({"session_id": uuid4().hex, "topic_id": topic["topic_id"], "date": day.isoformat(), "subject": topic["subject"],
                     "topic": topic["topic"], "difficulty": topic["difficulty"],
                     "minutes": minutes, "hours": round(minutes / 60, 2), "type": kind})

    for offset in range(days):
        day = today + timedelta(days=offset)
        remaining = day_capacity(day)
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

    return {"topics": topics, "plan": plan, "summary": {
        "available_minutes": capacity, "required_study_minutes": required,
        "scheduled_study_minutes": studied, "revision_minutes": revised,
        "unscheduled_minutes": required - studied,
        "coverage_percent": round(100 * studied / required, 1) if required else 100.0,
        "fully_scheduled_topics": len(completed), "total_topics": len(topics),
        "unused_minutes": capacity - studied - revised},
        "unscheduled_topics": [
            {"topic_id": t["topic_id"], "subject": t["subject"], "topic": t["topic"],
             "difficulty": t["difficulty"], "remaining_minutes": t["remaining"]}
            for t in queue]}
