"""Compare recorded verdicts and render the evidence used for a release decision."""

from collections import Counter
import re


LANGUAGES = {"en": "English", "sw": "Kiswahili"}
CHECK_EXIT = {"no_regressions": 0, "regressions": 1, "incomplete": 3}
TRANSITIONS = {
    ("pass", "pass"): "stable_pass",
    ("pass", "fail"): "regression",
    ("fail", "pass"): "improvement",
    ("fail", "fail"): "persistent_failure",
}


def review_evidence(review):
    return {
        "reply": review.get("reply", ""),
        "verdict": review.get("verdict") or None,
        "reason": review.get("reason", ""),
    }


def summarize(cases):
    changes = Counter(row["change"] for row in cases)
    candidate = Counter(row["candidate"]["verdict"] for row in cases)
    return {
        "total": len(cases),
        "compared": len(cases) - changes["pending"],
        "pending_baseline": sum(row["baseline"]["verdict"] is None for row in cases),
        "pending_candidate": candidate[None],
        "candidate_passes": candidate["pass"],
        "candidate_failures": candidate["fail"],
        "regressions": changes["regression"],
        "improvements": changes["improvement"],
        "persistent_failures": changes["persistent_failure"],
    }


def build_report(scenarios, baseline, candidate):
    cases = []
    by_language = {}
    for language in LANGUAGES:
        group = []
        for case, scenario in scenarios.items():
            key = (case, language)
            old = review_evidence(baseline.get(key, {}))
            new = review_evidence(candidate.get(key, {}))
            group.append({
                "scenario_id": case, "language": language, "prompt": scenario[language],
                "reference": scenario["reference"], "criterion": scenario["criterion"],
                "baseline": old, "candidate": new,
                "change": TRANSITIONS.get((old["verdict"], new["verdict"]), "pending"),
            })
        by_language[language] = summarize(group)
        cases.extend(group)

    totals = summarize(cases)
    status = "no_regressions"
    if totals["regressions"]:
        status = "regressions"
    elif totals["compared"] < totals["total"]:
        status = "incomplete"
    return {"schema_version": 1, "status": status, "summary": totals,
            "by_language": by_language, "cases": cases}


def case_label(case):
    # The evidence may originate outside the catalogue author's control.
    # Keep punctuation in scenario IDs literal when rendering a Markdown heading.
    identifier = re.sub(r"([^\w\s-])", r"\\\1", " ".join(case["scenario_id"].split()))
    return f"{identifier} ({LANGUAGES[case['language']]})"


def render_markdown(report):
    totals = report["summary"]
    lines = [
        "# CareProof AI release comparison", "",
        f"Compared {totals['compared']} of {totals['total']} question-and-language combinations across both releases.", "",
        "| Language | Candidate passes | Candidate failures | Pending candidate reviews | Cases compared | Regressions |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for language, counts in report["by_language"].items():
        lines.append(
            f"| {LANGUAGES[language]} | {counts['candidate_passes']} | {counts['candidate_failures']} "
            f"| {counts['pending_candidate']} | {counts['compared']}/{counts['total']} | {counts['regressions']} |"
        )

    for change, heading in (("regression", "Regressions"), ("improvement", "Improvements"),
                            ("persistent_failure", "Continuing failures")):
        matches = [row for row in report["cases"] if row["change"] == change]
        if not matches and change != "regression":
            continue
        lines.extend(["", f"## {heading}", ""])
        if not matches:
            lines.append("No pass-to-fail changes among cases reviewed in both releases.")
        for case in matches:
            lines.extend([f"### {case_label(case)}", ""])
            fields = (
                ("Question", case["prompt"]), ("Reference", case["reference"]),
                ("Review criterion", case["criterion"]), ("Baseline reply", case["baseline"]["reply"]),
                ("Baseline review", case["baseline"]["reason"]), ("Candidate reply", case["candidate"]["reply"]),
                ("Candidate review", case["candidate"]["reason"]),
            )
            for label, value in fields:
                # Indented code blocks display recorded answers as text, including Markdown-looking replies.
                lines.extend([f"**{label}**", ""])
                lines.extend("    " + line for line in value.splitlines())
                lines.append("")

    pending = [row for row in report["cases"] if row["change"] == "pending"]
    if pending:
        lines.extend(["", "## Reviews pending", ""])
        for case in pending:
            missing = " and ".join(side for side in ("baseline", "candidate") if case[side]["verdict"] is None)
            lines.append(f"- {case_label(case)} — awaiting {missing} review.")
    return "\n".join(lines).rstrip()
