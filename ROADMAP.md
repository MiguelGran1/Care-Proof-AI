# Product roadmap

The first pilot is for a team that ships a healthcare chatbot in Kenya. Its release reviewer should be able to answer one question quickly. Which answers got worse, in which language, and what evidence explains the change?

## Working today

The offline comparison joins two CSV review sheets to a bilingual scenario catalogue. The demo covers Friday closing time and booking confirmations. It shows the exact reply and reference behind a regression and reports how many prompts had reviews in both releases.

## Next GitHub issue

**Export a bilingual reviewer worksheet.** A reviewer currently has to copy scenario IDs and find prompts in a second file. Build one worksheet they can open in a spreadsheet, complete, and feed directly back into the comparison.

Acceptance criteria

- With the bundled catalogue, an export has four rows, one for each scenario and language.
- Each row includes the stable ID, language, prompt, reference, criterion, and empty fields for reply, verdict, and reason.
- A reviewer can fill in the worksheet and pass it unchanged to the existing comparison command.
- A test checks the full export-and-compare round trip, including a Kiswahili prompt with a comma and a row left pending.

## First pilot

1. Work with a bilingual reviewer to draft ten paired scenarios and check that each translation tests the same behavior. Use fictional administrative cases and record the reference for each.
2. Arrange a trial with one chatbot team. Compare two authorized releases against the same scenarios and have the reviewer record the replies, verdicts, and reasons.
3. Ask the team which findings changed a release decision and whether they would pay to repeat the review. Record the answer before expanding the catalogue.

The longer-term target is 150–300 clinician-reviewed scenarios. For clinical cases, record the public guidance, its version, and the qualified reviewer's sign-off. The four starter prompts cover clinic administration.
