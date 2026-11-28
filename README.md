# CareProof AI

CareProof AI helps teams building healthcare chatbots in Kenya find answers that got worse between releases. It imports recorded replies, prepares a bilingual reviewer worksheet, and compares human-entered verdicts. Each changed answer is traceable to its question, reference fact, and review notes.

[Read a complete sample comparison](demo/release-report.md)

## Try the first comparison

Clone the project and run the bundled comparison with Python 3.10 or newer. After cloning, the CLI runs offline using the Python standard library.

```sh
git clone https://github.com/MiguelGran1/Care-Proof-AI.git
cd Care-Proof-AI
python careproof.py
```

On Windows, you can use `py -3` in place of `python`. On Linux and macOS, `python3` also works. The default command prints Markdown.

The demo compares ten fictional clinic-administration questions in two languages. Nineteen of the twenty candidate answers pass. The Kiswahili Friday closing time changes from **16:00** to **18:00**, a regression. The English step-free entrance answer changes from the south entrance to the correct east entrance, an improvement.

The bundled prompts, chatbot replies, and verdicts are synthetic. Independent language review and a pilot with a live chatbot team are tracked in [the roadmap](ROADMAP.md).

## Prepare a reviewer worksheet

```sh
python careproof.py --export-worksheet reviews.csv
```

Open the UTF-8 CSV in a spreadsheet. The demo produces twenty rows, one for each scenario and language. Each row shows the question, reference fact, and passing criterion together. Choose a new output filename for each export so you can keep earlier reviews.

### Import replies you already have

```sh
python careproof.py --export-worksheet candidate-review.csv --responses demo/recorded-replies.jsonl
```

This creates twenty review rows and fills in the two replies present in the [sample capture](demo/recorded-replies.jsonl). A capture is a UTF-8 JSON Lines file. Each line contains one object with the nonblank string fields `scenario_id`, `language` (`en` or `sw`), and `reply`. Record one reply per scenario and language for a single release. The importer matches by key in any order and reports the input line for invalid, unknown, or repeated entries.

The reviewer supplies the verdict and reason. Missing replies stay blank. For captured text that a spreadsheet might interpret as a formula, the export adds a visible `Text | ` prefix and records the affected column in `literal_fields`. Keeping that column lets CareProof recover the original text during comparison.

### Record the review

Save a copy for each release. Enter the observed answer in `reply`, mark `verdict` as `pass` or `fail`, and explain the decision in `reason`. Leave the verdict blank while a review is pending. Save the completed sheets as UTF-8 CSV with their original column headers.

## Compare two completed worksheets

```sh
python careproof.py --baseline release-1.csv --candidate release-2.csv
```

The report matches rows by scenario ID and language. A passing baseline followed by a failing candidate is a regression. The opposite transition is an improvement. A failure in both releases is a continuing failure. A missing verdict on either side leaves that comparison pending. The “Cases compared” column counts only combinations that have both verdicts.

When a worksheet contains its prompt, reference or criterion, CareProof verifies those fields against the selected catalogue. This catches accidental comparisons across different questions or grading criteria. The original [five-column review format](demo/baseline.csv) also works and relies on the catalogue selected for the run.

For your own catalogue, copy [the scenario sheet](demo/scenarios.csv) and give each scenario a stable ID, a reference, a passing criterion, and equivalent English and Kiswahili questions. Add `--scenarios scenarios.csv` to both the export and comparison commands.

## Use the comparison in CI

```sh
python careproof.py --baseline demo/baseline.csv --candidate demo/candidate.csv --format json --check
```

JSON report version 1 includes `status`, overall `summary`, counts `by_language`, and `cases` containing both replies, both reviewers’ reasons, and the change classification. Markdown and JSON use the same comparison. With valid input, the CLI writes the report even when a check flags a problem.

| Exit code with `--check` | Meaning |
| --- | --- |
| 0 | Every pair of release verdicts is complete and there are zero new regressions. Continuing failures are still listed. |
| 1 | At least one confirmed regression. This takes priority when other cases also await review. |
| 2 | An argument or input is invalid. The diagnostic is written to standard error. |
| 3 | Some verdicts are missing and the reviewed cases show zero regressions. |

The bundled comparison deliberately returns **1** with `--check`. For a complete comparison that returns **0**, use `demo/baseline.csv` for both releases. Omit `--check` to generate either report format with a zero exit status for valid inputs.

## Continue development

[The roadmap](ROADMAP.md) describes the next pilot milestone. For each feature, open an issue, work on a branch, and review the pull request before merging. [The contributor notes](AGENTS.md) give a new collaborator or coding session the commands and conventions to pick up the work.

```sh
python -m unittest discover -s tests -v
```

The [GitHub Actions workflow](.github/workflows/checks.yml) runs the suite on Ubuntu with Python 3.10 and Windows with Python 3.12. It also renders the demo comparison in the job summary. The tests verify the checked-in sample report against a fresh CLI run.
