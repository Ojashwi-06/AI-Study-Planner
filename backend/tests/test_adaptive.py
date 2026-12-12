import unittest
from datetime import date, timedelta
from planner.ai_scheduler import generate_ai_plan

class AdaptiveTests(unittest.TestCase):
    def plan(self, completed, days=2):
        start = date(2026, 1, 1)
        return generate_ai_plan([
            {"topic_id": "a", "subject": "CS", "topic": "Graphs",
             "difficulty": "hard", "completed_minutes": completed}
        ], start + timedelta(days=days), 2, start_date=start)

    def test_partial_completion(self):
        result = self.plan(90)
        self.assertEqual(result["summary"]["required_study_minutes"], 150)
        self.assertEqual(result["summary"]["scheduled_study_minutes"], 150)

    def test_completed_topic(self):
        result = self.plan(240)
        self.assertEqual(result["summary"]["required_study_minutes"], 0)
        self.assertTrue(all(s["type"] == "revision" for s in result["plan"]))

    def test_ids(self):
        result = self.plan(0)
        self.assertTrue(all(s["topic_id"] == "a" for s in result["plan"]))
        ids = [s["session_id"] for s in result["plan"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_shortfall(self):
        result = self.plan(30, 1)
        self.assertEqual(result["summary"]["unscheduled_minutes"], 90)
