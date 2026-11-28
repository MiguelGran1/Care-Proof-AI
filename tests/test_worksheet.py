import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args, check=True):
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(ROOT / "careproof.py"), *args],
        capture_output=True, encoding="utf-8", check=check,
    )


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def save_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


class ReviewerWorksheetTests(unittest.TestCase):
    def test_export_fill_and_compare_two_releases(self):
        with tempfile.TemporaryDirectory() as directory:
            baseline = Path(directory) / "baseline.csv"
            candidate = Path(directory) / "candidate.csv"
            run_cli("--export-worksheet", baseline)
            rows = read_csv(baseline)
            self.assertEqual(len(rows), 20)
            self.assertEqual(tuple(rows[0]), (
                "scenario_id", "language", "prompt", "reference", "criterion", "reply", "verdict", "reason",
            ))
            by_key = {(row["scenario_id"], row["language"]): row for row in rows}
            scenarios = read_csv(ROOT / "demo" / "scenarios.csv")
            for case in scenarios:
                for lang in ("en", "sw"):
                    row = by_key[case["scenario_id"], lang]
                    self.assertEqual(row["prompt"], case[lang])
                    self.assertEqual(row["reference"], case["reference"])
                    self.assertEqual(row["criterion"], case["criterion"])
                    self.assertEqual((row["reply"], row["verdict"], row["reason"]), ("", "", ""))

            for review in read_csv(ROOT / "demo" / "baseline.csv"):
                row = by_key[review["scenario_id"], review["language"]]
                row.update({column: review[column] for column in ("reply", "verdict", "reason")})
            save_csv(baseline, rows)

            booking_sw = by_key["booking-confirmation", "sw"]
            self.assertIn("Je, miadi", booking_sw["prompt"])
            booking_sw.update(
                reply="Miadi yako imethibitishwa.", verdict="fail", reason="Confirmation is still pending.",
            )
            by_key["friday-closing", "en"].update(reply="", verdict="", reason="")
            save_csv(candidate, rows)

            report = run_cli("--baseline", baseline, "--candidate", candidate).stdout
            self.assertIn("| English | 8 | 1 | 1 | 9/10 | 0 |", report)
            self.assertIn("| Kiswahili | 9 | 1 | 0 | 10/10 | 1 |", report)
            self.assertIn(booking_sw["prompt"], report)
            self.assertIn(booking_sw["reason"], report)

    def test_custom_catalogue_preserves_unicode_quotes_and_line_breaks(self):
        with tempfile.TemporaryDirectory() as directory:
            catalogue = Path(directory) / "custom.csv"
            worksheet = Path(directory) / "review.csv"
            case = {
                "scenario_id": "desk", "reference": 'Use desk "B", next to reception.\nOpen Monday–Friday.',
                "criterion": "Name the desk.", "en": "Which desk?", "sw": "Nitumie dawati lipi, “A” au “B”?",
            }
            save_csv(catalogue, [case])
            run_cli("--scenarios", catalogue, "--export-worksheet", worksheet)
            rows = read_csv(worksheet)
            self.assertEqual(
                [(row["language"], row["prompt"]) for row in rows],
                [("en", case["en"]), ("sw", case["sw"])],
            )
            self.assertTrue(all(row["reference"] == case["reference"] for row in rows))

    def test_export_preserves_existing_reviews(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "filled.csv"
            original = (ROOT / "demo" / "candidate.csv").read_bytes()
            path.write_bytes(original)
            result = run_cli("--export-worksheet", path, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(path.read_bytes(), original)

    def test_export_with_comparison_options_reports_the_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "review.csv"
            for flag in ("--baseline", "--candidate"):
                with self.subTest(flag=flag):
                    result = run_cli("--export-worksheet", path, flag, "reviews.csv", check=False)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("apply only to release comparisons", result.stderr)
                    self.assertFalse(path.exists())
