from datetime import date, timedelta

DIFFICULTY_WEIGHT = {
    "easy": 1,
    "medium": 1.5,
    "hard": 2
}

def generate_ai_plan(topics, exam_date, daily_hours):
    today = date.today()
    total_days = (exam_date - today).days

    weighted_topics = []
    for t in topics:
        weighted_topics.append({
            "topic": t["topic"],
            "subject": t["subject"],
            "hours": DIFFICULTY_WEIGHT[t["difficulty"]] * 2  # base 2 hrs
        })

    plan = []
    current_day = today

    for _ in range(total_days):
        capacity = daily_hours
        while capacity > 0 and weighted_topics:
            t = weighted_topics[0]
            used = min(capacity, t["hours"])
            plan.append({
                "date": current_day.isoformat(),
                "subject": t["subject"],
                "topic": t["topic"],
                "hours": round(used, 1)
            })
            t["hours"] -= used
            capacity -= used
            if t["hours"] <= 0:
                weighted_topics.pop(0)
        current_day += timedelta(days=1)

    return plan
