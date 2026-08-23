# Story Content Automation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the complete Story Content Automation coding-test project: Vietnamese idea input, Gemini structured story generation, deterministic validation, and one-row spreadsheet persistence.

**Architecture:** `StoryService` owns orchestration. The LLM adapter only generates `StoryDraft`; validators decide validity; application code builds `StoryRecord`; repositories persist records through Excel or Google Sheets behind a common interface.

**Tech Stack:** Python 3.12, Pydantic v2, google-genai, Tenacity, openpyxl, gspread, pytest, Streamlit, argparse.

**Spec:** `CODEX_MASTER_PROMPT.md` and `docs/spec/*.md`.

## Global Constraints

- Use Python 3.12.
- Use `google-genai` with `LLM_MODEL`, default `gemini-2.5-flash`.
- Use Pydantic v2.
- Use bounded API retry independently from bounded invalid-content regeneration.
- Maximum content generation attempts is `2`.
- Support both `excel` and `google_sheets` storage backends by configuration.
- Do not add LangChain, LangGraph, agent frameworks, Redis, Celery, Kafka, Temporal, databases, microservices, RAG, authentication, or unrelated functionality.
- Invalid input must not call Gemini or storage.
- Invalid `StoryDraft` must never reach persistence.
- A successful workflow appends exactly one complete row.

---

### Task 1: Test Scaffold and Domain Contracts

**Files:**
- Create: `tests/unit/test_validators.py`
- Create: `tests/unit/test_record_builder.py`
- Create: `tests/unit/test_mapper.py`
- Create: `pytest.ini`
- Later create: `src/story_automation/domain/models.py`, `src/story_automation/domain/validators.py`, `src/story_automation/domain/record_builder.py`, `src/story_automation/storage/mapper.py`

**Interfaces:**
- Produces: `StoryIdea`, `Chapter`, `StoryDraft`, `StoryRecord`, `ValidationIssue`, `validate_story_idea`, `validate_story_draft`, `validate_story_record`, `build_story_record`, `SpreadsheetMapper`.

- [x] Write failing validator tests for valid five chapters, four chapters, six chapters, empty opening, empty chapter, duplicate number, wrong order, and invalid idea.
- [x] Run `python -m pytest tests/unit/test_validators.py -v` and confirm module import failure.
- [x] Implement domain models, exceptions, and validators.
- [x] Run validator tests and confirm pass.
- [x] Write failing record builder tests for ID pattern, timestamp, chapter flattening, and deterministic full story.
- [x] Implement record builder.
- [x] Run record builder tests and confirm pass.
- [x] Write failing mapper test for default header and row order.
- [x] Implement mapper.
- [x] Run mapper tests and confirm pass.

### Task 2: Prompt Builder, Service Orchestration, and Excel Repository

**Files:**
- Create: `tests/unit/test_prompt_builder.py`
- Create: `tests/unit/test_story_service.py`
- Create: `tests/integration/test_excel_repository.py`
- Later create: `src/story_automation/generation/prompt_builder.py`, `src/story_automation/generation/generator.py`, `src/story_automation/storage/base.py`, `src/story_automation/storage/excel.py`, `src/story_automation/services/story_service.py`

**Interfaces:**
- Consumes: domain models, validators, record builder, mapper.
- Produces: `PromptBuilder`, `StoryGenerator`, `StoryRepository`, `ExcelStoryRepository`, `StoryService.create_story(idea_text: str) -> CreateStoryResult`.

- [x] Write failing prompt builder tests for initial prompt and validation-feedback regeneration prompt.
- [x] Implement prompt builder.
- [x] Run prompt builder tests and confirm pass.
- [x] Write failing StoryService tests for happy path, invalid-then-valid regeneration, invalid twice, persistence failure, and invalid input.
- [x] Implement repository protocol, generator wrapper, and StoryService.
- [x] Run StoryService tests and confirm pass.
- [x] Write failing Excel integration test using `tmp_path` and a real workbook.
- [x] Implement Excel repository.
- [x] Run Excel integration test and confirm pass.

### Task 3: External Adapters, Bootstrap, CLI, UI, Docs

**Files:**
- Create: `src/story_automation/config.py`
- Create: `src/story_automation/logging_config.py`
- Create: `src/story_automation/generation/gemini_client.py`
- Create: `src/story_automation/storage/google_sheets.py`
- Create: `src/story_automation/bootstrap.py`
- Create: `src/story_automation/cli.py`
- Create: `app.py`
- Create: `.env.example`
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `pyproject.toml`
- Create: `README.md`

**Interfaces:**
- Consumes: StoryService, repositories, generator.
- Produces: environment-driven app factory, Gemini structured output adapter, Google Sheets repository, CLI create command, Streamlit single-screen UI.

- [x] Add dependencies and project packaging.
- [x] Add `.env.example` and `.gitignore`.
- [x] Implement settings validation and repository factory.
- [x] Implement Gemini client with structured output and Tenacity retry.
- [x] Implement Google Sheets repository with service-account auth and append verification.
- [x] Implement CLI `create` command.
- [x] Implement Streamlit UI that calls `StoryService`.
- [x] Write README with setup, Excel mode, Google Sheets mode, CLI, Streamlit, tests, and troubleshooting.

### Task 4: Verification

**Files:**
- Inspect all implementation and docs files.

**Interfaces:**
- Verifies acceptance criteria in `docs/spec/07-acceptance-criteria.md`.

- [x] Run `pytest`.
- [x] Run Excel end-to-end with a fake generator or test path and verify the workbook row.
- [x] Verify invalid input does not call generation or persistence through tests.
- [x] Verify invalid generated output cannot be saved through tests.
- [x] Inspect `.gitignore` for secrets.
- [x] Inspect `.env.example`.
- [x] Report Gemini and Google Sheets live checks as not run if credentials are unavailable.
