from datetime import date, timedelta
from collections import deque
from uuid import uuid4
from planner.ai_scheduler import topic_minutes, DIFFICULTY_MINUTES

def generate_semester_plan(topics, weekly_minutes, *, start_date=None):
    today = start_date or date.today()
    if not topics:
        raise ValueError("Add at least one topic.")
    if len(weekly_minutes) != 7 or any(type(v) is not int or not 0 <= v <= 720 for v in weekly_minutes) or not any(weekly_minutes):
        raise ValueError("Provide seven daily capacities with some study time.")
    priority = {"high": 3, "medium": 2, "low": 1}
    queue = deque()
    for t in sorted(topics, key=lambda t: (t["exam_date"], -priority[t.get("priority", "medium")], -DIFFICULTY_MINUTES[t["difficulty"]])):
        if not 1 <= (t["exam_date"] - today).days <= 365:
            raise ValueError("All exam dates must be 1 to 365 days away.")
        remaining = topic_minutes(t) - t.get("completed_minutes", 0)
        if remaining < 0:
            raise ValueError("Completed minutes exceed workload.")
        if remaining:
            queue.append(dict(t, remaining=remaining))
    required = sum(t["remaining"] for t in queue)
    plan, unscheduled = [], []
    days = (max(t["exam_date"] for t in topics) - today).days
    capacity = 0
    for offset in range(days):
        day = today + timedelta(days=offset)
        available = weekly_minutes[day.weekday()]
        capacity += available
        while queue and queue[0]["exam_date"] <= day:
            unscheduled.append(queue.popleft())
        while available and queue:
            t = queue[0]
            used = min(available, t["remaining"])
            plan.append({"session_id": uuid4().hex, "subject_id": t["subject_id"], "subject": t["subject"], "topic_id": t["topic_id"], "topic": t["topic"], "date": day.isoformat(), "minutes": used, "type": "study"})
            available -= used
            t["remaining"] -= used
            if not t["remaining"]:
                queue.popleft()
    unscheduled.extend(queue)
    missing = sum(t["remaining"] for t in unscheduled)
    return {"plan": plan, "unscheduled_topics": unscheduled, "summary": {"available_minutes": capacity, "required_study_minutes": required, "scheduled_study_minutes": required-missing, "unscheduled_minutes": missing, "coverage_percent": round(100*(required-missing)/required, 1) if required else 100.0}}
