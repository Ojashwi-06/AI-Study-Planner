import unittest
from datetime import date
from planner.ai_scheduler import generate_ai_plan

class TopicPreferencesTests(unittest.TestCase):
    def test_priority_before_difficulty(self):
        topics = [
            {"subject": "M1", "topic": "Hard low", "difficulty": "hard", "priority": "low", "estimated_minutes": 60},
            {"subject": "M1", "topic": "Easy high", "difficulty": "easy", "priority": "high", "estimated_minutes": 45},
        ]
        result = generate_ai_plan(topics, date(2027, 1, 2), 1, start_date=date(2027, 1, 1))
        self.assertEqual(result["plan"][0]["topic"], "Easy high")
        self.assertEqual(result["plan"][0]["minutes"], 45)
        self.assertEqual(result["summary"]["unscheduled_minutes"], 45)

    def test_custom_duration_with_progress(self):
        topics = [{"subject": "M1", "topic": "A", "difficulty": "hard", "estimated_minutes": 90, "completed_minutes": 60}]
        result = generate_ai_plan(topics, date(2027, 1, 2), 1, start_date=date(2027, 1, 1))
        self.assertEqual(result["summary"]["required_study_minutes"], 30)
        self.assertEqual(result["summary"]["scheduled_study_minutes"], 30)

    def test_default_duration(self):
        topics = [{"subject": "M1", "topic": "A", "difficulty": "easy", "estimated_minutes": None}]
        result = generate_ai_plan(topics, date(2027, 1, 2), 1, start_date=date(2027, 1, 1))
        self.assertEqual(result["summary"]["required_study_minutes"], 120)
