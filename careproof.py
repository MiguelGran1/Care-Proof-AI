"""Prepare bilingual reviewer worksheets and compare recorded reviews across releases."""

import argparse
import csv
import json
from pathlib import Path

from release_report import CHECK_EXIT, LANGUAGES, build_report, render_markdown

DEMO = Path(__file__).resolve().parent / "demo"
TEXT_PREFIX = "Text | "


def needs_literal_cell(value):
    formula_prefixes = ("=", "+", "-", "@", "＝", "＋", "－", "＠")
    return value.lstrip().startswith(formula_prefixes) or value.startswith(("\t", "\r", "\n"))


def csv_rows(path, columns, context_columns=()):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        missing = set(columns).difference(header)
        if missing:
            raise ValueError(f"{path.name} is missing columns: {', '.join(sorted(missing))}")
        if len(header) != len(set(header)):
            raise ValueError(f"{path.name} has duplicate column names")
        columns = (*columns, *(field for field in context_columns if field in header))
        for row in reader:
            if None in row or any(row[key] is None for key in columns):
                raise ValueError(f"{path.name} has a malformed row at line {reader.line_num}")
            marked = (row.get("literal_fields") or "").split()
            for key in marked:
                value = row.get(key) or ""
                if value.startswith(TEXT_PREFIX) and needs_literal_cell(value[len(TEXT_PREFIX):]):
                    row[key] = value[len(TEXT_PREFIX):]
            yield {key: row[key] if key == "reply" else row[key].strip() for key in columns}


def load_scenarios(path):
    scenarios = {}
    for row in csv_rows(path, ("scenario_id", "reference", "criterion", *LANGUAGES)):
        if not all(row.values()):
            raise ValueError(f"{path.name} has a scenario with a blank field")
        case = row["scenario_id"]
        if case in scenarios:
            raise ValueError(f"{path.name} repeats scenario {case}")
        scenarios[case] = row
    if not scenarios:
        raise ValueError(f"{path.name} has no scenarios")
    return scenarios


def unique_json_fields(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"duplicate JSON field {key!r}")
        record[key] = value
    return record


def load_recorded_replies(path, scenarios):
    replies = {}
    required = ("scenario_id", "language", "reply")
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            source = f"{path.name}, line {number}"
            try:
                record = json.loads(line, object_pairs_hook=unique_json_fields)
            except ValueError as exc:
                raise ValueError(f"{source}: {exc}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"{source} must contain a JSON object")
            for field in required:
                if not isinstance(record.get(field), str) or not record[field].strip():
                    raise ValueError(f"{source} needs a nonblank string in {field!r}")
            case, language = record["scenario_id"].strip(), record["language"].strip()
            key = (case, language)
            if case not in scenarios or language not in LANGUAGES:
                raise ValueError(f"{source} has an unknown scenario or language: {key}")
            if key in replies:
                raise ValueError(f"{source} repeats a recorded reply for {key}")
            replies[key] = record["reply"]
    return replies


def export_worksheet(path, scenarios, replies=None):
    replies = replies or {}
    columns = ("scenario_id", "language", "prompt", "reference", "criterion", "reply", "verdict", "reason")
    rows = []
    for case, scenario in scenarios.items():
        for language in LANGUAGES:
            row = {
                "scenario_id": case, "language": language, "prompt": scenario[language],
                "reference": scenario["reference"], "criterion": scenario["criterion"],
                "reply": replies.get((case, language), ""),
            }
            marked = [field for field, value in row.items() if needs_literal_cell(value)]
            if marked:
                for field in marked:
                    row[field] = TEXT_PREFIX + row[field]
                row["literal_fields"] = " ".join(marked)
            rows.append(row)
    if any("literal_fields" in row for row in rows):
        columns += ("literal_fields",)
    stream = path.open("x", encoding="utf-8-sig", newline="")
    try:
        with stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, UnicodeError, csv.Error, KeyboardInterrupt):
        path.unlink(missing_ok=True)
        raise


def load_reviews(path, scenarios):
    reviews = {}
    required = ("scenario_id", "language", "reply", "verdict", "reason")
    for row in csv_rows(path, required, ("prompt", "reference", "criterion")):
        case, language = row["scenario_id"], row["language"]
        key = (case, language)
        if case not in scenarios or language not in LANGUAGES:
            raise ValueError(f"{path.name} has an unknown scenario or language: {key}")
        if key in reviews:
            raise ValueError(f"{path.name} has two reviews for {key}")
        scenario = scenarios[case]
        for field, expected in (("prompt", scenario[language]), ("reference", scenario["reference"]),
                                ("criterion", scenario["criterion"])):
            if field in row and row[field] != expected:
                raise ValueError(f"{path.name}: {field} differs from the selected catalogue for {key}")
        if row["verdict"] not in ("", "pass", "fail"):
            raise ValueError(f"{path.name} has an invalid verdict for {key}")
        if row["verdict"] and not (row["reply"].strip() and row["reason"]):
            raise ValueError(f"{path.name} needs a reply and a reason for the verdict on {key}")
        reviews[key] = row
    return reviews


def compare(scenarios, baseline, candidate):
    return render_markdown(build_report(scenarios, baseline, candidate))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", type=Path, default=DEMO / "scenarios.csv", help="Bilingual scenario catalogue")
    parser.add_argument("--baseline", type=Path, help="Baseline reviews (defaults to the bundled baseline)")
    parser.add_argument("--candidate", type=Path, help="Candidate reviews (defaults to the bundled candidate)")
    parser.add_argument("--export-worksheet", type=Path, metavar="NEW.csv", help="Create a new reviewer worksheet")
    parser.add_argument("--responses", type=Path, metavar="REPLIES.jsonl",
                        help="Prefill a new worksheet from recorded replies")
    parser.add_argument("--format", choices=("markdown", "json"), help="Comparison output (default: markdown)")
    parser.add_argument("--check", action="store_true", help="Return a nonzero status for regressions or missing reviews")
    args = parser.parse_args()
    if args.export_worksheet and (args.baseline or args.candidate):
        parser.error("--baseline and --candidate apply only to release comparisons")
    if args.export_worksheet and (args.format or args.check):
        parser.error("--format and --check apply only to release comparisons")
    if args.responses and not args.export_worksheet:
        parser.error("--responses requires --export-worksheet")
    try:
        scenarios = load_scenarios(args.scenarios)
        if args.export_worksheet:
            replies = load_recorded_replies(args.responses, scenarios) if args.responses else {}
            export_worksheet(args.export_worksheet, scenarios, replies)
            print(f"Created {args.export_worksheet} with {len(scenarios) * len(LANGUAGES)} review rows.")
            if args.responses:
                print(f"Prefilled {len(replies)} replies. Verdicts await review.")
            return 0
        baseline = load_reviews(args.baseline or DEMO / "baseline.csv", scenarios)
        candidate = load_reviews(args.candidate or DEMO / "candidate.csv", scenarios)
    except (OSError, ValueError, csv.Error) as exc:
        label = "Worksheet export failed" if args.export_worksheet else "Input error"
        parser.exit(2, f"{label}: {exc}\n")
    report = build_report(scenarios, baseline, candidate)
    print(json.dumps(report, indent=2) if args.format == "json" else render_markdown(report))
    return CHECK_EXIT[report["status"]] if args.check else 0


if __name__ == "__main__":
    raise SystemExit(main())
