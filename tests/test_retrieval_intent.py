import unittest
from prepmate.chat_engine import requested_category, requested_level

class RetrievalIntentTests(unittest.TestCase):
    def test_sql_topic(self):
        self.assertEqual(requested_category("Suggest beginner resources for SQL"), "SQL")
    def test_python_topic(self):
        self.assertEqual(requested_category("Suggest intermediate Python resources"), "Python")
    def test_general_advanced_has_no_topic_filter(self):
        self.assertIsNone(requested_category("Suggest advanced resources for my preparation"))
    def test_difficulty_detection(self):
        self.assertEqual(requested_level("Suggest advanced resources"), "Advanced")

if __name__ == "__main__":
    unittest.main()
