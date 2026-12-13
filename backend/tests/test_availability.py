import unittest
from datetime import date
from planner.ai_scheduler import generate_ai_plan

class AvailabilityTests(unittest.TestCase):
    def test_rest_day_and_capacity(self):
        topics = [{"subject":"M1","topic":"A","difficulty":"hard"}]
        result = generate_ai_plan(topics,date(2027,1,7),3,start_date=date(2027,1,4),weekly_minutes=[60,0,90,0,0,0,0])
        self.assertEqual(result["summary"]["available_minutes"],150)
        self.assertEqual([s["date"] for s in result["plan"]],["2027-01-04","2027-01-06"])
        self.assertEqual(result["summary"]["unscheduled_minutes"],90)

    def test_invalid_availability(self):
        topics = [{"subject":"M1","topic":"A","difficulty":"easy"}]
        for weekly in ([0]*7,[60]*6,[721]*7):
            with self.assertRaises(ValueError):
                generate_ai_plan(topics,date(2027,1,7),3,start_date=date(2027,1,4),weekly_minutes=weekly)
