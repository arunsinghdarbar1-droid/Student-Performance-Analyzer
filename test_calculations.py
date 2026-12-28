"""Regression tests for stored student-mark validation.

Run with: python -m unittest -v test_calculations
"""
import unittest

from main import SUBJECTS, calculate_result


def student_with_marks(value="50"):
    record = {"Name": "Sample Student", "Roll No": "TEST-001"}
    record.update({subject: value for subject in SUBJECTS})
    return record


class CalculateResultTests(unittest.TestCase):
    def test_accepts_boundary_marks(self):
        result = calculate_result(student_with_marks("100"))
        self.assertEqual(result["total"], 500)
        self.assertEqual(result["percentage"], 100)
        self.assertEqual(result["grade"], "A+")
        self.assertEqual(result["result"], "PASS")

        zero_result = calculate_result(student_with_marks("0"))
        self.assertEqual(zero_result["percentage"], 0)
        self.assertEqual(zero_result["result"], "FAIL")

    def test_rejects_non_numeric_stored_mark(self):
        record = student_with_marks("50")
        record[SUBJECTS[0]] = "absent"
        with self.assertRaisesRegex(ValueError, "could not convert"):
            calculate_result(record)

    def test_rejects_empty_csv_mark_without_leaking_type_error(self):
        record = student_with_marks("50")
        record[SUBJECTS[0]] = None
        with self.assertRaisesRegex(ValueError, "float\\(\\) argument"):
            calculate_result(record)

    def test_rejects_non_finite_stored_marks(self):
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "between 0 and 100"):
                    calculate_result(student_with_marks(value))

    def test_rejects_out_of_range_stored_marks(self):
        for value in ("-0.01", "100.01"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "between 0 and 100"):
                    calculate_result(student_with_marks(value))

    def test_exact_subject_pass_mark_is_accepted(self):
        result = calculate_result(student_with_marks("40"))
        self.assertEqual(result["percentage"], 40)
        self.assertEqual(result["grade"], "D")
        self.assertEqual(result["result"], "PASS")

    def test_one_mark_below_subject_threshold_fails_even_with_high_average(self):
        record = student_with_marks("100")
        record[SUBJECTS[0]] = "39.99"

        result = calculate_result(record)

        self.assertGreaterEqual(result["percentage"], 80)
        self.assertEqual(result["grade"], "A")
        self.assertEqual(result["result"], "FAIL")


if __name__ == "__main__":
    unittest.main()
