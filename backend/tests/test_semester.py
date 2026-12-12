import unittest
from datetime import date
from planner.semester_scheduler import generate_semester_plan

class SemesterTests(unittest.TestCase):
    def topic(self, name, deadline, minutes, priority="medium", done=0):
        return dict(subject_id=name, subject=name, topic_id=name, topic=name, exam_date=deadline, estimated_minutes=minutes, difficulty="medium", priority=priority, completed_minutes=done)

    def test_shared_capacity_and_deadline(self):
        topics = [self.topic("Later",date(2027,1,6),90,"high"), self.topic("Earlier",date(2027,1,5),90,"low")]
        result = generate_semester_plan(topics,[60]*7,start_date=date(2027,1,4))
        self.assertEqual([(s["subject"],s["minutes"]) for s in result["plan"]],[("Earlier",60),("Later",60)])
        self.assertEqual(result["summary"]["unscheduled_minutes"],60)

    def test_completed_work(self):
        result = generate_semester_plan([self.topic("A",date(2027,1,6),90,done=60)],[60]*7,start_date=date(2027,1,4))
        self.assertEqual(result["summary"]["required_study_minutes"],30)
        self.assertEqual(result["summary"]["unscheduled_minutes"],0)
