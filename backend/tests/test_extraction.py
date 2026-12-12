import unittest
from planner.topic_extractor import extract_structured_topics
from planner.difficulty_estimator import estimate_difficulty

class ExtractionTests(unittest.TestCase):
    def test_modules_and_lists(self):
        result = extract_structured_topics("Module 3\nClustering: K-Means, DBSCAN.\nUnit IV\nPCA; SVD")
        self.assertEqual([t["topic"] for t in result], ["K-Means", "DBSCAN", "PCA", "SVD"])
        self.assertEqual([t["subject"] for t in result], ["Module 3", "Module 3", "Unit IV", "Unit IV"])

    def test_duplicates(self):
        self.assertEqual(len(extract_structured_topics("Unit 1\nTrees, trees, Trees")), 1)

    def test_references(self):
        result = extract_structured_topics("Unit 1\nGraphs\nReferences\nBook by Author")
        self.assertEqual([t["topic"] for t in result], ["Graphs"])

    def test_empty(self):
        self.assertEqual(extract_structured_topics("  \n"), [])

    def test_difficulty(self):
        self.assertEqual(estimate_difficulty("Introduction to advanced algorithms"), "hard")
        self.assertEqual(estimate_difficulty("PCA"), "hard")
        self.assertEqual(estimate_difficulty("Basics"), "easy")
        self.assertEqual(estimate_difficulty("DBSCAN"), "medium")
