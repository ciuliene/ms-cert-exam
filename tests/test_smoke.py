"""Simple smoke tests for the exam simulator modules."""

import unittest

from ms_cert_exam.fallback_questions import get_fallback_questions
from ms_cert_exam.models import Exam, Question


class TestModels(unittest.TestCase):
    def test_exam_str(self):
        exam = Exam(
            uid="exam.az-900",
            title="Azure Fundamentals",
            display_name="AZ-900",
            levels=["beginner"],
            roles=["data-engineer"],
        )
        self.assertIn("AZ-900", str(exam))
        self.assertIn("beginner", str(exam))

    def test_question_correct_letter(self):
        q = Question(
            id="abc",
            question="What is 2+2?",
            options=["3", "4", "5", "6"],
            correct_index=1,
            explanation="Basic math.",
        )
        self.assertEqual(q.correct_letter, "B")


class TestFallbackQuestions(unittest.TestCase):
    def test_get_questions(self):
        questions = get_fallback_questions(5)
        self.assertEqual(len(questions), 5)
        for q in questions:
            self.assertEqual(len(q.options), 4)
            self.assertTrue(0 <= q.correct_index < 4)

    def test_get_more_than_available(self):
        # Should not fail; returns all available and shuffles
        questions = get_fallback_questions(100)
        self.assertLessEqual(len(questions), 10)


if __name__ == "__main__":
    unittest.main()
