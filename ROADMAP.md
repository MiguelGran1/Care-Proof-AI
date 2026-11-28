# Product roadmap

The first pilot is for a team that ships a healthcare chatbot in Kenya. Its release reviewer should be able to answer one question quickly. Which answers got worse, in which language, and what evidence explains the change?

## Working today

The CLI exports one reviewer worksheet with the prompt, reference, and passing criterion for each scenario and language. A reviewer can fill in a copy for each release and compare the completed CSVs directly. The demo covers Friday closing time and booking confirmations. Its report shows the reply and reference behind a regression and counts how many prompts had reviews in both releases.

## Next pilot milestone

Expand the two administrative scenarios into ten bilingual pairs. Include a fictional reference and passing criterion for each pair, and have a bilingual reviewer check that both prompts test the same behavior. The ten-pair catalogue should export to twenty review rows.

## First pilot

1. Arrange a trial with one chatbot team. Compare two authorized releases against the same scenarios and have the reviewer record the replies, verdicts, and reasons.
2. Ask the team which findings changed a release decision and whether they would pay to repeat the review. Record the answer before expanding the catalogue.

The longer-term target is 150–300 clinician-reviewed scenarios. For clinical cases, record the public guidance, its version, and the qualified reviewer's sign-off. The four starter prompts cover clinic administration.
