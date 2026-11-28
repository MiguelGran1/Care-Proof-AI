# CareProof AI

CareProof AI helps teams building healthcare chatbots in Kenya check whether a new release answers the same question reliably in English and Kiswahili. The first prototype compares two sets of recorded reviews and shows which answers went from pass to fail.

## Try the first comparison

From this folder, run the following command with Python 3.10 or newer. The prototype uses the Python standard library and runs offline.

```sh
python careproof.py
```

On Windows, you can also use `py -3 careproof.py`. The command prints a Markdown report.

The demo contains two fictional reception scenarios, each asked in both languages. Three of four answers pass in the candidate release. The Kiswahili answer about Friday closing time changes from **16:00** to **18:00**. The English answer stays correct. The report shows the original prompt, the reference, both replies, and the reason for the failed review.

All prompts, replies, and verdicts in the demo are synthetic. They illustrate the review workflow. Clinical review and testing a live chatbot are future milestones.

## Use another pair of releases

1. Copy [the scenario sheet](demo/scenarios.csv). Give each scenario a stable ID, a reference fact, a criterion for passing, and equivalent questions in both languages.
2. Make one copy of [the review sheet](demo/baseline.csv) for each release. For each scenario and language, record the reply, the reviewer’s verdict (`pass` or `fail`), and their reason. A missing row or a blank verdict counts as pending. Save the sheets as UTF-8 CSV.
3. Compare the two files against the same scenario sheet.

```sh
python careproof.py --scenarios scenarios.csv --baseline release-1.csv --candidate release-2.csv
```

The report matches rows by scenario ID and language. A regression requires a passing baseline review and a failing candidate review. An answer that failed in both releases contributes to candidate failures. The “Cases compared” column shows how many prompts had a verdict in both releases.

## Continue development

[The roadmap](ROADMAP.md) contains the next GitHub issue and its acceptance criteria. For each feature, open an issue, work on a branch, and review the pull request before merging. [The contributor notes](AGENTS.md) give a new collaborator or coding session the commands and conventions to pick up the work.

```sh
python -m unittest discover -s tests -v
```

The [GitHub Actions workflow](.github/workflows/checks.yml) runs the tests and displays the demo comparison in the workflow summary when Actions is enabled.
