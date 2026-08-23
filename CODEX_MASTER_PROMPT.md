# Codex Master Implementation Prompt

You are implementing a complete coding-test project named **Story Content Automation**.

Your task is to build the project end-to-end according to the specification files under:

```text
docs/spec/
```

Treat those files as the **source of truth**.

Read all of them before modifying or creating implementation code:

```text
docs/spec/01-requirements.md
docs/spec/02-business-workflow.md
docs/spec/03-data-contract.md
docs/spec/04-validation-spec.md
docs/spec/05-generation-prompt-spec.md
docs/spec/06-technical-architecture.md
docs/spec/07-acceptance-criteria.md
docs/spec/08-implementation-plan.md
```

## Goal

Implement the minimum required workflow completely:

```text
User Idea
→ Content Generation
→ Validation
→ Save to Spreadsheet
```

The final system must:

1. accept a Vietnamese story idea;
2. generate a structured Vietnamese story using Gemini;
3. require an opening and exactly five chapters;
4. validate generated output before persistence;
5. regenerate invalid output with a bounded content-attempt policy;
6. construct Story ID, timestamp, and full story in application code;
7. append exactly one complete row to the configured storage;
8. support both Excel and Google Sheets;
9. never persist invalid or partial generated content;
10. provide CLI usage;
11. provide a simple Streamlit UI after core functionality is stable;
12. include tests and reproducible README instructions.

## Mandatory Technical Direction

Use:

- Python 3.12;
- `google-genai`;
- Gemini model configured through environment, default `gemini-2.5-flash`;
- Pydantic v2;
- Tenacity or equivalent bounded retry logic;
- `openpyxl`;
- `gspread` or official Google Sheets API;
- pytest;
- Streamlit for the UI.

Do **not** introduce:

- LangChain;
- LangGraph;
- agent frameworks;
- Redis;
- Celery;
- Kafka;
- Temporal;
- databases;
- microservices;
- RAG;
- authentication;
- unrelated functionality.

This is a small coding-test project. Keep the implementation clear and proportional.

## Architecture

Follow the architecture in `06-technical-architecture.md`.

Core responsibilities:

```text
LLM generates.
Validator decides.
Application constructs.
Repository persists.
StoryService controls the workflow.
```

Keep these boundaries strict.

### Domain

Implement domain models for:

```text
StoryIdea
Chapter
StoryDraft
StoryRecord
SaveResult
CreateStoryResult
```

### Generation

Implement:

```text
PromptBuilder
GeminiClient
StoryGenerator
```

The Gemini call must use structured output / schema-guided generation rather than free-text Markdown parsing as the primary mechanism.

### Validation

Implement deterministic validation rules exactly as described in `04-validation-spec.md`.

Important:

```text
len(chapters) == 5
chapter numbers == [1,2,3,4,5]
title/opening/chapter titles/chapter contents are non-empty
```

Invalid content must never reach a repository.

### Record Builder

Application code must generate:

```text
story_id
created_at
full_story
```

The LLM must not generate the final Story ID or `full_story`.

Recommended ID:

```text
STORY-{YYYYMMDD}-{SHORT_UUID}
```

### Persistence

Define a small repository interface.

Implement:

```text
ExcelStoryRepository
GoogleSheetsStoryRepository
```

The service must use the repository abstraction rather than calling `openpyxl` or `gspread` directly.

Use a spreadsheet mapper so the column schema can be changed without touching generation/domain code.

Default row schema:

```text
ID
Idea
Title
Opening
Chapter 1
Chapter 2
Chapter 3
Chapter 4
Chapter 5
Full Story
Created At
```

### StoryService

`StoryService` is the orchestration layer.

Required flow:

```text
validate input
→ generate StoryDraft
→ validate StoryDraft
→ if invalid, send validation feedback and regenerate full StoryDraft
→ if valid, build StoryRecord
→ validate StoryRecord
→ repository.append(record)
→ return result
```

Maximum content generation attempts:

```text
2
```

Infrastructure retry and invalid-content regeneration are independent.

## Error Handling

Implement clear application exceptions/status mapping.

At minimum distinguish:

```text
INPUT_INVALID
LLM_API_FAILED
GENERATION_FAILED
INTERNAL_ERROR
SAVE_FAILED
COMPLETED
```

Do not use broad `except Exception` blocks that hide meaningful failures unless used only at the outermost UI/CLI boundary after specific errors have already been mapped/logged.

## Configuration

Provide `.env.example` with:

```env
APP_ENV=development
LOG_LEVEL=INFO

GEMINI_API_KEY=
LLM_MODEL=gemini-2.5-flash

GOOGLE_SHEET_ID=
GOOGLE_WORKSHEET_NAME=Stories
GOOGLE_AUTH_MODE=adc

EXCEL_FILE_PATH=data/stories.xlsx
EXCEL_SHEET_NAME=Stories
```

Validate configuration early.

Do not commit real secrets.

## Logging

Generate a `run_id` per workflow.

Log meaningful events:

```text
story_request_received
input_validated
generation_started
generation_completed
validation_failed
validation_passed
record_built
persistence_started
persistence_completed
workflow_completed
workflow_failed
```

Never log secrets.

## CLI

Provide an end-to-end CLI command, for example:

```bash
python -m story_automation.cli create \
  --idea "Một câu chuyện tu tiên..."
```

On success print:

- status;
- Story ID;
- storage backend;
- saved location/file.

On failure show the meaningful application error/status.

## Streamlit UI

Implement after core tests pass.

A single-screen UI is enough:

```text
Story idea textarea
Generate & Save button
progress/status
Story ID
Title
Opening
Chapter 1..5 preview
saved location
```

The UI must call `StoryService`.

Do not duplicate business logic in `app.py`.

## Testing Requirements

Implement tests before claiming completion.

Mandatory validator tests:

- valid five chapters;
- four chapters;
- six chapters;
- empty opening;
- empty chapter;
- duplicate chapter number;
- wrong chapter order.

Mandatory StoryService tests using fakes/mocks:

### Happy path

```text
valid first draft
→ generator called once
→ repository called once
→ completed
```

### Regeneration

```text
first invalid
second valid
→ generator called twice
→ repository called once
```

### Exhausted generation

```text
first invalid
second invalid
→ GenerationFailedError
→ repository called zero times
```

### Persistence failure

```text
valid record
→ repository throws StorageError
→ workflow not completed
```

Add Excel integration test using a temporary workbook.

External Gemini/Google tests must be marked/optional so normal unit tests do not require network credentials.

## Critical Invariants

These must always hold:

```text
1. Invalid StoryDraft is never persisted.
2. A successful request appends exactly one complete row.
3. Persistence happens only after complete validation.
4. Save failure is never reported as COMPLETED.
5. The LLM is not responsible for workflow control.
6. The UI and CLI reuse the same StoryService.
```

## Implementation Process

Follow `08-implementation-plan.md`.

Do not jump directly to UI.

Recommended sequence:

```text
bootstrap
→ config
→ domain models
→ validation
→ record builder
→ prompt builder
→ Gemini client
→ generator
→ mapper
→ Excel repository
→ StoryService
→ core tests
→ Google Sheets repository
→ CLI
→ Streamlit
→ logging
→ integration tests
→ README
→ final verification
```

## Verification Before Completion

Before stating that the task is complete:

1. run the full unit-test suite;
2. show the test command and real result;
3. run Excel end-to-end;
4. verify the produced Excel row;
5. if Google credentials are available, run Google Sheets end-to-end;
6. verify invalid input does not call generation/persistence;
7. verify invalid generated output cannot be saved;
8. inspect `.gitignore` for secrets;
9. inspect `.env.example`;
10. review implementation against every acceptance criterion in `07-acceptance-criteria.md`.

If external credentials are unavailable, do not fake success. Clearly state which integration could not be exercised and ensure the code/test boundary is ready for it.

## Documentation

Write a complete `README.md` containing:

- project overview;
- architecture summary;
- setup;
- virtual environment;
- dependency installation;
- `.env` setup;
- Gemini API configuration;
- Excel mode;
- Google ADC/OAuth setup;
- enabling Google Sheets API and logging in with Application Default Credentials;
- CLI usage;
- Streamlit usage;
- tests;
- integration tests;
- troubleshooting;
- project structure;
- example story idea.

## Final Output Expected From You

After implementation, provide a concise completion report containing:

1. files/modules implemented;
2. tests executed and results;
3. end-to-end flows verified;
4. any integrations not run because credentials were unavailable;
5. exact commands to run CLI;
6. exact command to run Streamlit;
7. known limitations, if any.

Do not silently deviate from the specifications. If two spec statements appear inconsistent, choose the interpretation that best preserves the core workflow and critical invariants, and document the decision.
