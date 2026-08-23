# 08 — Implementation Plan

## Priority

```text
Correct core workflow
> Tests
> Excel + Google Sheets
> CLI
> Streamlit UI
> UI polish
```

## Phase 0 — Bootstrap

Create package structure, dependencies, pytest config, `.gitignore`, `.env.example`.

Exit:

```text
project installs
package imports
test runner starts via python -m pytest
```

## Phase 1 — Config

Implement typed settings for:

```text
APP_ENV
LOG_LEVEL
GEMINI_API_KEY
LLM_MODEL
GOOGLE_SHEET_ID
GOOGLE_WORKSHEET_NAME
GOOGLE_AUTH_MODE
EXCEL_FILE_PATH
EXCEL_SHEET_NAME
```

Fail fast on invalid selected-backend configuration.

## Phase 2 — Domain Models

Implement:

- `StoryIdea`
- `Chapter`
- `StoryDraft`
- `StoryRecord`
- `SaveResult`
- `CreateStoryResult`

No external-service imports in domain models.

## Phase 3 — Validation

Implement:

```text
validate_story_idea()
validate_story_draft()
validate_story_record()
```

Use structured validation errors with rule IDs.

Write validator tests immediately.

## Phase 4 — Record Builder

Implement:

- Story ID;
- timestamp;
- chapter flattening;
- full-story assembly.

Write unit tests.

## Phase 5 — Prompt Builder

Implement:

- initial generation prompt;
- regeneration prompt;
- validation-feedback formatting.

Write prompt-builder tests.

## Phase 6 — Gemini Client

Implement:

- `google-genai`;
- structured output using StoryDraft schema;
- model/key from config;
- timeout/error mapping;
- transient retry.

No business validation here.

## Phase 7 — Story Generator

Implement:

```text
idea
→ prompt
→ GeminiClient
→ StoryDraft
```

Support optional validation feedback.

## Phase 8 — Spreadsheet Mapper

Implement default row/header mapping.

Keep it isolated so evaluator template can be changed later.

## Phase 9 — Excel Repository

Implement Excel first because it has no cloud credentials.

Support:

- file create;
- sheet create;
- headers;
- append;
- save.

Add integration test using temporary file.

## Phase 10 — StoryService

Implement the entire core orchestration:

```text
validate input
→ generate
→ validate
→ regenerate if needed
→ build record
→ validate record
→ append
→ return result
```

Critical invariant:

```text
repository.append() is never called before validation succeeds
```

## Phase 11 — Core Service Tests

Use fake generator and fake repository.

Required:

1. valid → repository once;
2. invalid → valid → repository once;
3. invalid → invalid → repository zero;
4. storage error → not completed.

Do not proceed to UI until these pass.

## Phase 12 — Google Sheets Repository

Implement ADC auth, configured spreadsheet/worksheet, append, verification, error mapping.

Manually test with a dedicated test sheet.

## Phase 13 — Bootstrap/Repository Registry

Select repository from the Streamlit UI or CLI runtime storage choice.

Construct:

```text
GeminiClient
→ StoryGenerator
→ Repository
→ StoryService
```

No DI framework.

## Phase 14 — CLI

Add `create` command.

Example:

```bash
python -m story_automation.cli create \
  --idea "Một câu chuyện tu tiên..."
```

Show final status, Story ID, backend, location.

## Phase 15 — Streamlit UI

After core stable.

Single screen:

- idea textarea;
- `Generate & Save`;
- progress/status;
- Story ID;
- title;
- opening;
- chapter expanders;
- saved location.

UI must call `StoryService`.

## Phase 16 — Logging

Add `run_id` and structured/consistent event logging.

Do not log secrets.

## Phase 17 — Integration Testing

- Excel automatic integration.
- Gemini optional marked integration.
- Google Sheets optional/manual marked integration.

Normal unit tests must not require network/API credentials.

## Phase 18 — README

Document:

1. overview;
2. architecture;
3. install;
4. `.env`;
5. Gemini setup;
6. Excel mode;
7. Google ADC/OAuth setup;
8. CLI;
9. Streamlit;
10. tests;
11. troubleshooting;
12. project structure.

## Phase 19 — Final Verification

Run:

```text
python -m pytest
Excel E2E
Google Sheets E2E
empty input test
bad storage config test
```

Check produced spreadsheet manually.

## Phase 20 — Demo

Recommended video:

```text
1. Show project/spec briefly.
2. Show .env.example.
3. Launch Streamlit.
4. Enter Vietnamese idea.
5. Generate & Save.
6. Show generated story.
7. Open Google Sheet.
8. Show new row.
9. Run a second idea.
10. Optional: switch to Excel and show output.
11. Show empty input validation.
```

## Stop Conditions

Do not build UI before core service tests pass.

Do not declare completion before both configured persistence modes have been tested.

Do not allow invalid StoryDraft to reach persistence.

## Non-Goals During Implementation

Do not add:

- LangChain/LangGraph;
- database;
- Redis;
- Celery;
- Kafka;
- microservices;
- authentication;
- RAG;
- web crawling;
- multi-agent workflow;
- approval workflow.
