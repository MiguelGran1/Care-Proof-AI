# Product roadmap

The first pilot is for a team that ships a healthcare chatbot in Kenya. Its release reviewer should be able to answer one question quickly. Which answers got worse, in which language, and what evidence explains the change?

## Working today

The CLI exports one reviewer worksheet with the prompt, reference, and passing criterion for each scenario and language. A reviewer can fill in a copy for each release and compare the completed CSVs directly. The catalogue covers ten fictional administrative scenarios, including opening hours, appointment changes, step-free access, interpreter requests, and visitor services. Its report shows the evidence behind a regression and how many prompts had verdicts in both releases.

## Next pilot milestone

The ten drafted pairs export to twenty review rows. An independent bilingual reviewer still needs to check that the English and Kiswahili versions ask for the same information. In [issue #3](https://github.com/MiguelGran1/Care-Proof-AI/issues/3), record the catalogue commit and which IDs were accepted or corrected. Preserve the original scenario IDs when correcting wording.

## First pilot

1. Arrange a trial with one chatbot team. Compare two authorized releases against the same scenarios and have the reviewer record the replies, verdicts, and reasons.
2. Ask the team which findings changed a release decision and whether they would pay to repeat the review. Record the answer before expanding the catalogue.

The longer-term target is 150–300 clinician-reviewed scenarios. For clinical cases, record the public guidance, its version, and the qualified reviewer's sign-off. The current catalogue covers administrative questions.
