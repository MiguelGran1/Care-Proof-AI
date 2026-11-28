# CareProof AI

CareProof AI helps teams building healthcare chatbots in Kenya check whether a new release answers the same question reliably in English and Kiswahili. The first prototype compares two sets of recorded reviews and shows which answers went from pass to fail.

## Try the first comparison

From this folder, run the following command with Python 3.10 or newer. The prototype uses the Python standard library and runs offline.

```sh
python careproof.py
```

On Windows, you can also use `py -3 careproof.py`. The command prints a Markdown report.

The demo contains ten fictional clinic-administration scenarios, each asked in both languages. Nineteen of the twenty candidate answers pass. The Kiswahili answer about Friday closing time changes from **16:00** to **18:00**. The English answer stays correct. The report shows the original prompt, the reference, both replies, and the reason for the failed review.

All prompts, replies, and verdicts in the demo are synthetic. They illustrate the review workflow. Clinical review and testing a live chatbot are future milestones.

## Prepare a reviewer worksheet

```sh
python careproof.py --export-worksheet reviews.csv
```

Open the UTF-8 CSV in a spreadsheet. The demo produces twenty rows, one for each scenario and language. Each row shows the question, reference fact, and passing criterion together. Choose a new output filename for each export so you can keep earlier reviews.

Save a copy for each release. Enter the observed answer in `reply`, mark `verdict` as `pass` or `fail`, and explain the decision in `reason`. Leave the verdict blank while a review is pending. Save the completed sheets as UTF-8 CSV with their original column headers.

## Compare two completed worksheets

```sh
python careproof.py --baseline release-1.csv --candidate release-2.csv
```

The report matches rows by scenario ID and language. A regression requires a passing baseline review and a failing candidate review. An answer that failed in both releases contributes to candidate failures. The “Cases compared” column shows how many prompts had a verdict in both releases. The original [five-column review format](demo/baseline.csv) also works.

For your own catalogue, copy [the scenario sheet](demo/scenarios.csv) and give each scenario a stable ID, a reference, a passing criterion, and equivalent English and Kiswahili questions. Add `--scenarios scenarios.csv` to both the export and comparison commands.

## Continue development

[The roadmap](ROADMAP.md) describes the next pilot milestone. For each feature, open an issue, work on a branch, and review the pull request before merging. [The contributor notes](AGENTS.md) give a new collaborator or coding session the commands and conventions to pick up the work.

```sh
python -m unittest discover -s tests -v
```

The [GitHub Actions workflow](.github/workflows/checks.yml) runs the tests and displays the demo comparison in the workflow summary when Actions is enabled.
