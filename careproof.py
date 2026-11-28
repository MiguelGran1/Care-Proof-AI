"""Compare recorded reviews of two releases against the same bilingual scenarios."""

import argparse
import csv
from pathlib import Path


DEMO = Path(__file__).resolve().parent / "demo"
LANGUAGES = {"en": "English", "sw": "Kiswahili"}


def csv_rows(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames or []
        missing = set(columns).difference(header)
        if missing:
            raise ValueError(f"{path.name} is missing columns: {', '.join(sorted(missing))}")
        if len(header) != len(set(header)):
            raise ValueError(f"{path.name} has duplicate column names")
        for row in reader:
            if None in row or any(row[key] is None for key in columns):
                raise ValueError(f"{path.name} has a malformed row at line {reader.line_num}")
            yield {key: row[key].strip() for key in columns}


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


def load_reviews(path, scenarios):
    reviews = {}
    for row in csv_rows(path, ("scenario_id", "language", "reply", "verdict", "reason")):
        case, language = row["scenario_id"], row["language"]
        key = (case, language)
        if case not in scenarios or language not in LANGUAGES:
            raise ValueError(f"{path.name} has an unknown scenario or language: {key}")
        if key in reviews:
            raise ValueError(f"{path.name} has two reviews for {key}")
        if row["verdict"] not in ("", "pass", "fail"):
            raise ValueError(f"{path.name} has an invalid verdict for {key}")
        if row["verdict"] and not (row["reply"] and row["reason"]):
            raise ValueError(f"{path.name} needs a reply and a reason for the verdict on {key}")
        reviews[key] = row
    return reviews


def compare(scenarios, baseline, candidate):
    lines = [
        "# CareProof AI release comparison",
        "",
        "| Language | Candidate passes | Candidate failures | Pending candidate reviews | Cases compared | Regressions |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    regressions = []
    for language, name in LANGUAGES.items():
        passed = failed = compared = regressed = 0
        for case, scenario in scenarios.items():
            old = baseline.get((case, language), {})
            new = candidate.get((case, language), {})
            before, after = old.get("verdict"), new.get("verdict")
            passed += after == "pass"
            failed += after == "fail"
            if before and after:
                compared += 1
            if (before, after) == ("pass", "fail"):
                regressed += 1
                regressions.append((case, language, scenario, old, new))
        total = len(scenarios)
        pending = total - passed - failed
        lines.append(f"| {name} | {passed} | {failed} | {pending} | {compared}/{total} | {regressed} |")

    lines.extend(["", "## Regressions", ""])
    if not regressions:
        lines.append("No pass-to-fail changes among cases reviewed in both releases.")
    for case, language, scenario, old, new in regressions:
        lines.extend([
            f"### {case} ({LANGUAGES[language]})",
            "",
            f"**Question** — {scenario[language]}",
            "",
            f"**Reference** — {scenario['reference']}",
            "",
            f"**Review criterion** — {scenario['criterion']}",
            "",
            f"**Baseline reply** — {old['reply']}",
            "",
            f"**Candidate reply** — {new['reply']}",
            "",
            f"**Reviewer's reason** — {new['reason']}",
            "",
        ])
    return "\n".join(lines).rstrip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenarios", type=Path, default=DEMO / "scenarios.csv")
    parser.add_argument("--baseline", type=Path, default=DEMO / "baseline.csv")
    parser.add_argument("--candidate", type=Path, default=DEMO / "candidate.csv")
    args = parser.parse_args()
    try:
        scenarios = load_scenarios(args.scenarios)
        baseline = load_reviews(args.baseline, scenarios)
        candidate = load_reviews(args.candidate, scenarios)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"Input error: {exc}\n")
    print(compare(scenarios, baseline, candidate))


if __name__ == "__main__":
    main()
