# Working on CareProof AI

Start with [the README](README.md) and [the roadmap](ROADMAP.md). On GitHub, check the open issue and associated pull requests to see whether work on the next milestone has begun.

- Run `python careproof.py` to reproduce the release comparison. Run `python -m unittest discover -s tests -v` to check changes.
- Keep a scenario ID stable across releases. The pair of scenario ID and language identifies a review. Preserve the distinction between a recorded failure and a missing review.
- Keep the bundled examples synthetic. Include the reference and review criterion for every new bilingual pair.
- In a pull request, link the issue, describe the behavior that changed, and record how you checked it. When a milestone lands, update the roadmap so another session can resume there.
