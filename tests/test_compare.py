import csv
import tempfile
import unittest
from pathlib import Path

from careproof import DEMO, compare, load_reviews, load_scenarios


class ReleaseComparisonTests(unittest.TestCase):
    def setUp(self):
        self.scenarios = load_scenarios(DEMO / "scenarios.csv")
        self.baseline = load_reviews(DEMO / "baseline.csv", self.scenarios)
        self.candidate = load_reviews(DEMO / "candidate.csv", self.scenarios)

    def test_demo_finds_one_kiswahili_regression_despite_shuffled_rows(self):
        report = compare(self.scenarios, self.baseline, self.candidate)
        self.assertIn("| English | 10 | 0 | 0 | 10/10 | 0 |", report)
        self.assertIn("| Kiswahili | 9 | 1 | 0 | 10/10 | 1 |", report)
        self.assertIn("### friday-closing (Kiswahili)", report)
        self.assertIn("18:00 while the reference gives 16:00", report)

    def test_absent_and_blank_verdicts_are_pending(self):
        del self.candidate["friday-closing", "sw"]
        self.candidate["booking-confirmation", "sw"]["verdict"] = ""
        report = compare(self.scenarios, self.baseline, self.candidate)
        self.assertIn("| Kiswahili | 8 | 0 | 2 | 8/10 | 0 |", report)

    def test_newly_reviewed_failure_has_no_baseline_for_comparison(self):
        del self.baseline["friday-closing", "sw"]
        report = compare(self.scenarios, self.baseline, self.candidate)
        self.assertIn("| Kiswahili | 9 | 1 | 0 | 9/10 | 0 |", report)

    def test_existing_failure_is_not_a_new_regression(self):
        self.baseline["friday-closing", "sw"]["verdict"] = "fail"
        report = compare(self.scenarios, self.baseline, self.candidate)
        self.assertIn("| Kiswahili | 9 | 1 | 0 | 10/10 | 0 |", report)

    def test_original_four_reviews_keep_new_cases_pending(self):
        original = {"friday-closing", "booking-confirmation"}
        baseline = {key: row for key, row in self.baseline.items() if key[0] in original}
        candidate = {key: row for key, row in self.candidate.items() if key[0] in original}
        report = compare(self.scenarios, baseline, candidate)
        self.assertIn("| English | 2 | 0 | 8 | 2/10 | 0 |", report)
        self.assertIn("| Kiswahili | 1 | 1 | 8 | 2/10 | 1 |", report)

    def test_invalid_review_rows_cannot_silently_distort_the_counts(self):
        first = next(iter(self.baseline.values()))
        variants = [
            ([first, first], "two reviews"),
            ([dict(first, scenario_id="unknown")], "unknown scenario"),
            ([dict(first, language="unknown")], "unknown scenario or language"),
            ([dict(first, verdict="maybe")], "invalid verdict"),
            ([dict(first, reason="")], "needs a reply and a reason"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reviews.csv"
            for rows, message in variants:
                with self.subTest(message=message):
                    with path.open("w", encoding="utf-8", newline="") as stream:
                        writer = csv.DictWriter(stream, fieldnames=first)
                        writer.writeheader()
                        writer.writerows(rows)
                    with self.assertRaisesRegex(ValueError, message):
                        load_reviews(path, self.scenarios)
