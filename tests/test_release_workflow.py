import json
import tempfile
import unittest
from pathlib import Path

from tests.cli_helpers import ROOT, read_csv, run_cli, save_csv


class ReleaseWorkflowTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.worksheet = self.directory / "worksheet.csv"
        self.capture = self.directory / "replies.jsonl"

    def test_demo_report_exposes_evidence_and_both_change_directions(self):
        result = run_cli("--format", "json", "--check", check=False)
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report["schema_version"], 1)
        self.assertEqual(report["status"], "regressions")
        self.assertEqual(report["summary"], {
            "total": 20, "compared": 20, "candidate_passes": 19, "candidate_failures": 1,
            "pending_candidate": 0, "pending_baseline": 0, "regressions": 1,
            "improvements": 1, "persistent_failures": 0,
        })
        cases = {(row["scenario_id"], row["language"]): row for row in report["cases"]}
        self.assertEqual(len(cases), 20)
        error = cases["friday-closing", "sw"]
        self.assertEqual(error["change"], "regression")
        self.assertIn("16:00", error["baseline"]["reply"])
        self.assertIn("18:00", error["candidate"]["reply"])
        fixed = cases["step-free-entrance", "en"]
        self.assertEqual(fixed["change"], "improvement")
        self.assertEqual(report["by_language"]["en"]["improvements"], 1)
        markdown = run_cli().stdout
        for row in (error, fixed):
            self.assertIn(row["prompt"], markdown)
            self.assertIn(row["candidate"]["reason"], markdown)

    def test_complete_unchanged_failure_is_visible_and_passes_regression_check(self):
        result = run_cli("--candidate", ROOT / "demo/baseline.csv", "--format", "json", "--check")
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "no_regressions")
        self.assertEqual(report["summary"]["persistent_failures"], 1)
        self.assertEqual(report["summary"]["regressions"], 0)

    def test_missing_reviews_on_different_sides_are_counted_per_case(self):
        rows = read_csv(ROOT / "demo/baseline.csv")
        old, new = self.directory / "old.csv", self.directory / "new.csv"
        save_csv(old, rows[1:])
        save_csv(new, [rows[0], *rows[2:]])
        args = ("--baseline", old, "--candidate", new)
        result = run_cli(*args, "--format", "json", "--check", check=False)
        self.assertEqual(result.returncode, 3)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "incomplete")
        self.assertEqual(data["summary"]["compared"], 18)
        self.assertEqual(data["summary"]["pending_baseline"], 1)
        self.assertEqual(data["summary"]["pending_candidate"], 1)
        text = run_cli(*args).stdout
        self.assertIn("friday-closing (English) — awaiting baseline review", text)
        self.assertIn("friday-closing (Kiswahili) — awaiting candidate review", text)

    def test_capture_to_review_to_report_preserves_text_and_pending_work(self):
        raw = ' - Maoni, “mapokezi”\n# A recorded heading'
        self.capture.write_text(json.dumps({
            "scenario_id": "booking-confirmation", "language": "sw", "reply": raw,
            "verdict": "pass", "source": "fictional",
        }, ensure_ascii=False) + "\n", encoding="utf-8-sig")
        run_cli("--responses", self.capture, "--export-worksheet", self.worksheet)
        rows = read_csv(self.worksheet)
        self.assertEqual(len(rows), 20)
        self.assertTrue(all(not row["verdict"] and not row["reason"] for row in rows))
        captured, = [row for row in rows if row["reply"]]
        self.assertEqual(captured["reply"], "Text | " + raw)
        self.assertEqual(captured["literal_fields"], "reply")
        self.assertEqual((captured["scenario_id"], captured["language"]), ("booking-confirmation", "sw"))

        before = run_cli("--candidate", self.worksheet, "--check", "--format", "json", check=False)
        self.assertEqual(before.returncode, 3)
        captured.update(verdict="fail", reason="The reply does not answer the booking question.")
        save_csv(self.worksheet, rows)
        result = run_cli("--candidate", self.worksheet, "--check", "--format", "json", check=False)
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report["summary"]["pending_candidate"], 19)
        error, = [row for row in report["cases"] if row["change"] == "regression"]
        self.assertEqual(error["candidate"]["reply"], raw)
        text = run_cli("--candidate", self.worksheet).stdout
        self.assertIn("\n    # A recorded heading", text)

    def test_invalid_capture_reports_source_line_and_creates_no_worksheet(self):
        good = {"scenario_id": "friday-closing", "language": "en", "reply": "16:00"}
        bad_lines = [
            (json.dumps(good), "repeats a recorded reply"),
            ('{"reply":"one","reply":"two"}', "duplicate JSON field"),
            (json.dumps(dict(good, language="fr")), "unknown scenario or language"),
            (json.dumps(dict(good, scenario_id="missing")), "unknown scenario or language"),
            (json.dumps(dict(good, reply=23)), "nonblank string"),
            (json.dumps(dict(good, reply="  ")), "nonblank string"),
            ("[]", "JSON object"), ("{broken", "line 3"),
        ]
        for bad, message in bad_lines:
            with self.subTest(bad=bad):
                self.capture.write_text(json.dumps(good) + "\n\n" + bad + "\n", encoding="utf-8")
                result = run_cli("--export-worksheet", self.worksheet, "--responses", self.capture, check=False)
                self.assertEqual(result.returncode, 2)
                self.assertIn("replies.jsonl, line 3", result.stderr)
                self.assertIn(message, result.stderr)
                self.assertFalse(self.worksheet.exists())

    def test_bundled_capture_can_be_used_out_of_order_and_as_either_release(self):
        run_cli("--export-worksheet", self.worksheet, "--responses", ROOT / "demo/recorded-replies.jsonl")
        rows = read_csv(self.worksheet)
        self.assertEqual(sum(bool(row["reply"]) for row in rows), 2)
        for option in ("--baseline", "--candidate"):
            with self.subTest(option=option):
                result = run_cli(option, self.worksheet, "--check", "--format", "json", check=False)
                self.assertEqual(result.returncode, 3)
                self.assertEqual(json.loads(result.stdout)["summary"]["compared"], 0)

    def test_worksheets_from_different_catalogues_fail_before_scoring(self):
        run_cli("--export-worksheet", self.worksheet)
        original = read_csv(self.worksheet)
        for field in ("prompt", "reference", "criterion"):
            with self.subTest(field=field):
                changed = [dict(row) for row in original]
                changed[0][field] = "Different catalogue version"
                save_csv(self.worksheet, changed)
                result = run_cli("--candidate", self.worksheet, "--check", "--format", "json", check=False)
                self.assertEqual(result.returncode, 2)
                self.assertIn(f"{field} differs", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_damaged_csv_and_whitespace_only_reviewed_reply_fail_validation(self):
        header = "scenario_id,language,reply,verdict,reason\n"
        for row in ('friday-closing,en,"unfinished', 'friday-closing,en,  ,pass,checked'):
            with self.subTest(row=row):
                self.worksheet.write_text(header + row, encoding="utf-8")
                result = run_cli("--candidate", self.worksheet, "--format", "json", check=False)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")

    def test_checked_in_report_matches_the_default_cli(self):
        snapshot = (ROOT / "demo" / "release-report.md").read_text(encoding="utf-8")
        self.assertEqual(run_cli().stdout, snapshot)

    def test_response_and_report_options_require_the_correct_mode(self):
        for args in (("--responses", self.capture), ("--export-worksheet", self.worksheet, "--check"),
                     ("--export-worksheet", self.worksheet, "--format", "json")):
            with self.subTest(args=args):
                self.assertEqual(run_cli(*args, check=False).returncode, 2)
                self.assertFalse(self.worksheet.exists())
