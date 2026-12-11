import unittest
from datetime import date, timedelta
from collections import Counter
from planner.ai_scheduler import generate_ai_plan


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.start = date(2026, 1, 1)
        self.topics = [
            {"subject": "CS", "topic": "Basics", "difficulty": "easy"},
            {"subject": "CS", "topic": "Algorithms", "difficulty": "hard"},
        ]

    def plan(self, days, hours):
        return generate_ai_plan(self.topics, self.start + timedelta(days=days),
                                hours, start_date=self.start)

    def test_capacity_and_priority(self):
        result = self.plan(2, 2)
        self.assertEqual(result["plan"][0]["topic"], "Algorithms")
        totals = Counter()
        for session in result["plan"]:
            totals[session["date"]] += session["minutes"]
        self.assertTrue(all(0 < n <= 120 for n in totals.values()))
        self.assertEqual(result["summary"]["unscheduled_minutes"], 120)
        self.assertEqual(result["unscheduled_topics"][0]["topic"], "Basics")

    def test_revision_with_surplus(self):
        result = self.plan(4, 2)
        self.assertEqual(result["summary"]["coverage_percent"], 100)
        self.assertEqual(result["summary"]["revision_minutes"], 96)
        self.assertEqual(result["unscheduled_topics"], [])
        self.assertEqual(sum(s["minutes"] for s in result["plan"]), 456)

    def test_exact_capacity(self):
        result = self.plan(3, 2)
        self.assertEqual(result["summary"]["revision_minutes"], 0)
        self.assertEqual(result["summary"]["coverage_percent"], 100)

    def test_invalid_inputs(self):
        for days, hours in [(0, 2), (-1, 2), (366, 2), (2, 0), (2, 13), (2, float("nan"))]:
            with self.assertRaises(ValueError):
                self.plan(days, hours)

    def test_empty_topics(self):
        with self.assertRaises(ValueError):
            generate_ai_plan([], self.start + timedelta(days=2), 2, start_date=self.start)
