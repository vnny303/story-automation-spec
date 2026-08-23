# 07 — Acceptance Criteria

## Core Workflow

### AC-01 — Accept valid Vietnamese idea
Given a valid idea, the workflow starts.

### AC-02 — Reject empty input
Empty/whitespace input returns `INPUT_INVALID`.

Gemini is not called and no spreadsheet write occurs.

### AC-03 — Generate story from idea
Generated content must be based on the supplied idea.

### AC-04 — Structured output
LLM response is parsed into `StoryDraft` using structured schema.

### AC-05 — Exactly five chapters
`len(chapters) == 5`.

### AC-06 — Correct chapter sequence
Numbers must equal `[1,2,3,4,5]`.

### AC-07 — Required content non-empty
Title, opening, chapter titles, and chapter contents must not be empty.

### AC-08 — Invalid story never persists
Repository must not receive invalid drafts.

### AC-09 — Controlled regeneration
First invalid generation triggers regeneration with validation feedback.

### AC-10 — Bounded generation
Two invalid content generations result in `GENERATION_FAILED` and zero rows appended.

## Record Building

### AC-11 — Application-generated Story ID
LLM must not generate the final Story ID.

Expected pattern:

```text
STORY-{YYYYMMDD}-{SHORT_UUID}
```

### AC-12 — Deterministic full story
`full_story` is assembled by application code from validated components.

### AC-13 — Application timestamp
`created_at` exists on final record.

### AC-14 — Complete StoryRecord
Before persistence, record includes:

- story_id;
- idea;
- title;
- opening;
- chapter_1..5;
- full_story;
- created_at.

## Persistence

### AC-15 — Exactly one row
A successful workflow appends exactly one spreadsheet row.

### AC-16 — No partial persistence
No chapter-by-chapter or partial rows.

### AC-17 — Google Sheets backend
Selecting `google_sheets` appends to the configured Sheet.

### AC-18 — Excel backend
Selecting `excel` appends to the configured Excel file.

### AC-19 — Backend by runtime choice
Switching storage backend does not require core business-code changes or Streamlit app restart.

### AC-20 — Excel initialization
If file/sheet/header does not exist, repository creates it according to policy.

### AC-21 — Spreadsheet mapping isolated
External template changes require mapper changes, not generation/domain changes.

## Failure Handling

### AC-22 — Save failure is not success
Persistence failure maps to `SAVE_FAILED`, never `COMPLETED`.

### AC-23 — Google auth failure is clear
Invalid/missing access produces a useful storage error.

### AC-24 — Excel write failure is clear
Permission/file-lock failures are not silently ignored.

## Retry

### AC-25 — LLM transient retry
Transient Gemini failures are retried with bounded policy.

### AC-26 — Retry mechanisms independent
API retry and invalid-content regeneration are separate.

## Configuration

### AC-27 — `.env.example`
Repository contains `.env.example` with no real secrets.

### AC-28 — Fail-fast config
Required settings for selected backend are validated at startup/bootstrap.

### AC-29 — Secrets ignored
`.env`, OAuth client secrets, ADC credential files, and API keys are not committed.

## Logging

### AC-30 — Run ID
Each workflow has a unique `run_id`.

### AC-31 — Important events logged
At least generation, validation, persistence, and final status are traceable.

### AC-32 — No secret logging
API/private keys are never logged.

## CLI

### AC-33 — CLI create command
User can create a story using CLI.

### AC-34 — CLI success result
CLI reports Story ID, storage, and saved location.

### AC-35 — CLI useful errors
Errors distinguish:

- `INPUT_INVALID`;
- `LLM_API_FAILED`;
- `GENERATION_FAILED`;
- `SAVE_FAILED`.

## UI

### AC-36 — Streamlit UI
UI supports idea input and `Generate & Save`.

### AC-37 — UI uses StoryService
No duplicated business workflow in the UI.

### AC-38 — Success preview
UI shows Story ID, title, save state, and content preview.

### AC-39 — Failure state
UI clearly reports failure and does not claim persistence succeeded.

## Tests

### AC-40 — Validator tests
Cover:

- valid 5 chapters;
- 4 chapters;
- 6 chapters;
- empty opening;
- empty chapter;
- duplicate numbers;
- wrong order.

### AC-41 — Record builder tests
Cover:

- Story ID;
- full-story assembly;
- chapter flattening;
- timestamp.

### AC-42 — Service happy path
Valid draft → generator once → repository once → completed.

### AC-43 — Regeneration path
Invalid then valid → generator twice → repository once.

### AC-44 — Exhausted generation
Invalid twice → error → repository zero times.

### AC-45 — Persistence failure
Storage error → workflow not completed.

### AC-46 — Excel integration
Temporary Excel workbook contains expected appended row.

## Manual E2E

### E2E-01 — Google Sheets
Idea → generation → validation → exactly one Google Sheets row → completed.

### E2E-02 — Excel
Idea → generation → validation → exactly one Excel row → completed.

### E2E-03 — Empty input
Input invalid → no Gemini call → spreadsheet unchanged.

### E2E-04 — Bad storage config
Generation may succeed but persistence fails → `SAVE_FAILED`.

## Definition of Done

Project is complete when:

```text
✓ User Idea → Generation → Validation → Save works
✓ exactly 5 chapters enforced
✓ invalid content never persists
✓ bounded regeneration works
✓ bounded API retry works
✓ Google Sheets works
✓ Excel works
✓ CLI works
✓ Streamlit UI works or is explicitly marked optional
✓ unit tests pass
✓ integration tests pass
✓ README is reproducible
✓ no secrets are committed
✓ demo can be reproduced by reviewer
```
