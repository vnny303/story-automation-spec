# 06 — Technical Solution Architecture

## 1. Architecture Goal

Implement a small production-minded Python application that satisfies:

```text
User Idea
→ Generation
→ Validation
→ Save to Spreadsheet
```

without unnecessary framework complexity.

Priorities:

1. correctness;
2. readability;
3. testability;
4. debuggability;
5. no invalid persistence;
6. configurable Google Sheets/Excel;
7. easy handover.

## 2. Stack

| Concern | Choice |
|---|---|
| Language | Python 3.12 |
| LLM | Gemini API |
| Model | `gemini-2.5-flash` |
| LLM SDK | `google-genai` |
| Models | Pydantic v2 |
| Retry | Tenacity |
| Google Sheets | gspread or Google Sheets API |
| Excel | openpyxl |
| Config | dotenv / Pydantic Settings |
| Tests | pytest |
| CLI | Typer or argparse |
| UI | Streamlit |
| Logging | Python logging |

Do not introduce agent/workflow frameworks unless the requirements change.

## 3. High-Level Architecture

```text
CLI / Streamlit
      ↓
StoryService
   ┌──┼─────────────┐
   ↓  ↓             ↓
Generator      Validator      RecordBuilder
   ↓
GeminiClient
   ↓
Gemini API

StoryService
   ↓
StoryRepository
   ├── GoogleSheetsStoryRepository
   └── ExcelStoryRepository
```

## 4. Folder Structure

```text
story-automation/
├── src/
│   └── story_automation/
│       ├── __init__.py
│       ├── config.py
│       ├── exceptions.py
│       ├── logging_config.py
│       ├── cli.py
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── models.py
│       │   ├── validators.py
│       │   └── record_builder.py
│       ├── generation/
│       │   ├── __init__.py
│       │   ├── prompt_builder.py
│       │   ├── generator.py
│       │   └── gemini_client.py
│       ├── storage/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── mapper.py
│       │   ├── google_sheets.py
│       │   └── excel.py
│       └── services/
│           ├── __init__.py
│           └── story_service.py
├── tests/
│   ├── unit/
│   └── integration/
├── docs/spec/
├── credentials/
├── data/
├── logs/
├── app.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## 5. Module Responsibilities

### `domain/models.py`

Contains:

- `StoryIdea`
- `Chapter`
- `StoryDraft`
- `StoryRecord`
- `SaveResult`
- `CreateStoryResult`

No external API dependency.

### `domain/validators.py`

Deterministic validation only.

Functions conceptually:

```text
validate_story_idea()
validate_story_draft()
validate_story_record()
```

### `domain/record_builder.py`

Transforms:

```text
StoryIdea + validated StoryDraft
→ StoryRecord
```

Responsibilities:

- Story ID;
- timestamp;
- whitespace normalization;
- flatten chapters;
- assemble full story.

### `generation/prompt_builder.py`

Centralizes:

- generation prompt;
- regeneration prompt;
- validation-feedback rendering.

### `generation/gemini_client.py`

External Gemini adapter.

Responsibilities:

- authentication;
- structured-output call;
- timeout;
- transient API retry;
- SDK exception mapping.

Must not perform business validation.

### `generation/generator.py`

Higher-level generator:

```text
idea
→ prompt
→ GeminiClient
→ StoryDraft
```

May receive validation feedback.

### `storage/base.py`

Repository contract:

```python
class StoryRepository(Protocol):
    def append(self, record: StoryRecord) -> SaveResult:
        ...
```

### `storage/mapper.py`

Maps:

```text
StoryRecord
→ spreadsheet row
```

Keeps spreadsheet-template differences out of core business logic.

### `storage/google_sheets.py`

Responsibilities:

- Application Default Credentials authentication;
- open spreadsheet;
- open worksheet;
- append one row;
- verify result;
- return `SaveResult`.

### `storage/excel.py`

Responsibilities:

- open/create workbook;
- create worksheet/header if needed;
- append one row;
- save;
- return `SaveResult`.

### `services/story_service.py`

Central orchestration.

Conceptual flow:

```python
validate_input(idea)

for generation_attempt in range(2):
    draft = generator.generate(idea, feedback)

    try:
        validate_story_draft(draft)
        break
    except StoryValidationError as exc:
        feedback = exc.details
else:
    raise GenerationFailedError()

record = build_story_record(idea, draft)
validate_story_record(record)
save_result = repository.append(record)

return CreateStoryResult(...)
```

## 6. Dependency Direction

Allowed:

```text
CLI/UI
→ StoryService
→ Generator / Validator / Builder / Repository Interface
→ Gemini / Google / Excel
```

Avoid:

```text
domain → gspread
validator → Gemini
generator → spreadsheet
```

## 7. Retry Layers

### API Retry

Inside Gemini client.

For transient infrastructure failures.

### Content Regeneration

Inside `StoryService`.

For successful API responses that fail business validation.

Keep these loops independent.

## 8. Configuration

Recommended `.env.example`:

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

Fail fast when selected backend lacks required configuration.

## 9. Exception Hierarchy

Keep small:

```text
StoryAutomationError
├── InputValidationError
├── LLMError
│   ├── LLMConnectionError
│   └── LLMResponseError
├── StoryValidationError
├── GenerationFailedError
├── RecordBuildError
└── StorageError
    ├── GoogleSheetsError
    └── ExcelStorageError
```

## 10. Logging

Generate a `run_id` for every workflow.

Log at minimum:

- request received;
- input validated;
- generation started/completed;
- validation pass/fail;
- record built;
- persistence started/completed;
- workflow completed/failed.

Never log:

- Gemini API key;
- Google private key;
- tokens.

## 11. CLI

Required core interface.

Example:

```bash
python -m story_automation.cli create \
  --idea "Một câu chuyện tu tiên..."
```

Success shows:

- completed status;
- Story ID;
- storage backend;
- saved location/file.

## 12. Streamlit UI

Simple single-screen UI:

```text
Story Content Automation

[ Story idea textarea ]

[ Generate & Save ]

Status:
- Generating...
- Validating...
- Saving...
- Completed / Error

Result:
- Story ID
- Title
- Opening
- Chapter 1..5 preview
```

UI must call `StoryService`.

Do not duplicate business logic in `app.py`.

## 13. Testing

### Unit

- validators;
- record builder;
- mapper;
- prompt builder;
- `StoryService` with fake generator/repository.

### Critical Service Tests

1. valid first generation → repository once;
2. invalid then valid → generator twice, repository once;
3. invalid twice → repository zero;
4. storage error → not completed.

### Integration

- Excel with temporary workbook;
- optional Gemini integration marker;
- optional Google Sheets integration/test spreadsheet.

Normal unit tests must not require external APIs.

## 14. Security

Do not commit:

```text
.env
credentials/oauth-client.json
application_default_credentials.json
API keys
private keys
```

Commit `.env.example`.

## 15. Architectural Principle

```text
LLM generates.
Validator decides.
Application constructs.
Repository persists.
StoryService controls the workflow.
```
