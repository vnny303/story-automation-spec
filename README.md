# Story Content Automation

Story Content Automation nhận một ý tưởng truyện tiếng Việt, tạo truyện bằng Gemini, kiểm tra cấu trúc bắt buộc, rồi lưu đúng một dòng hoàn chỉnh vào Excel hoặc Google Sheets.

## Business Workflow

```text
User Idea -> Content Generation -> Validation -> Save to Spreadsheet
```

Các invariant chính:

- Truyện phải có mở đầu và đúng 5 chương.
- Nội dung không hợp lệ không được lưu.
- Story ID, timestamp, và full story do ứng dụng tạo.
- CLI và Streamlit đều dùng chung `StoryService`.

## Architecture

```text
CLI / Streamlit
      -> bootstrap.create_story_service
      -> StoryService
      -> StoryGenerator / Validators / RecordBuilder / StoryRepository
      -> Gemini / Excel / Google Sheets
```

- `StoryGenerator` gọi Gemini để lấy `StoryDraft` có schema rõ ràng.
- Validators kiểm tra input, draft, và record bằng luật deterministic.
- Record builder tạo `StoryRecord` từ draft đã hợp lệ.
- Repository chỉ nhận `StoryRecord` đã được duyệt để append vào spreadsheet.

## Quick Start

Use Python 3.12.

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
copy .env.example .env
```

Set `GEMINI_API_KEY` in `.env`, then run:

```bash
python -m story_automation.cli create --storage excel --idea "Một thiếu niên bước vào thế giới tu tiên."
```

Run the UI:

```bash
streamlit run app.py
```

Run local tests:

```bash
pytest -m "not integration"
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

## Gemini API Setup

Set:

```env
GEMINI_API_KEY=your_api_key
LLM_MODEL=gemini-2.5-flash
```

Gemini is used only for structured story generation. The application does not use tools, function calling, agents, or RAG.

## Google OAuth / ADC Setup

Google Sheets uses Application Default Credentials (ADC).

```bash
gcloud config set project <PROJECT_ID>
gcloud auth application-default login \
  --client-id-file="credentials/oauth-client.json" \
  --scopes="https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/spreadsheets"
gcloud auth application-default set-quota-project <PROJECT_ID>
```

Then set:

```env
GOOGLE_AUTH_MODE=adc
GOOGLE_SHEET_ID=your_sheet_id
GOOGLE_WORKSHEET_NAME=Stories
```

`GOOGLE_AUTH_MODE=adc` does not contain credentials. Google tooling stores and refreshes ADC credentials outside this repository.

## Excel Setup

Set:

```env
EXCEL_FILE_PATH=data/stories.xlsx
EXCEL_SHEET_NAME=Stories
```

The Excel repository creates the workbook, worksheet, header, and readable formatting when needed.

## `.env` Configuration

```env
APP_ENV=development
LOG_LEVEL=INFO

GEMINI_API_KEY=
LLM_MODEL=gemini-2.5-flash

# Google Sheets
GOOGLE_AUTH_MODE=adc
GOOGLE_SHEET_ID=
GOOGLE_WORKSHEET_NAME=Stories

# Excel
EXCEL_FILE_PATH=data/stories.xlsx
EXCEL_SHEET_NAME=Stories
```

Do not commit `.env`, OAuth client secrets, ADC token files, refresh tokens, or API keys.

## CLI Usage

```bash
python -m story_automation.cli create --storage excel --idea "Một thiếu niên không có linh căn nhưng sở hữu năng lực kỳ lạ."
```

Use Google Sheets:

```bash
python -m story_automation.cli create --storage google_sheets --idea "Một cô gái quay về quá khứ."
```

Success output includes status, Story ID, storage backend, and saved location. Failure output maps to statuses such as `INPUT_INVALID`, `LLM_API_FAILED`, `GENERATION_FAILED`, and `SAVE_FAILED`.

## Streamlit Usage

```bash
streamlit run app.py
```

The UI is a single Vietnamese page with idea input, a Google Sheets / Excel storage selector, one generate/save button, status, summary fields, and expandable story preview sections. Select the storage backend in the UI; no `.env` edit or app restart is required.

## Tests

Unit tests:

```bash
pytest -m "not integration"
```

All local tests, including the safe Excel integration test:

```bash
pytest
```

Specific Excel integration:

```bash
pytest tests/integration/test_excel_repository.py -v
```

Real Google Sheets checks require ADC, `GOOGLE_SHEET_ID`, and a dedicated test worksheet. Do not embed secrets in tests.

## Integration Tests

- Excel integration uses a temporary workbook and requires no network.
- Google repository unit tests mock ADC and gspread.
- Any future real Google integration test must be marked `integration` and use environment configuration.

## Troubleshooting

- `GEMINI_API_KEY is required`: set `GEMINI_API_KEY` in `.env`.
- `GOOGLE_SHEET_ID is required`: set Google Sheets variables or select Excel in the UI/CLI.
- `GOOGLE_AUTH_MODE must be 'adc'`: set `GOOGLE_AUTH_MODE=adc`.
- Google ADC auth fails: rerun `gcloud auth application-default login` with the Sheets scope.
- Excel permission errors: close the workbook in Excel or use another `EXCEL_FILE_PATH`.

## Demo Flow

1. Show `.env.example`.
2. Run CLI in Excel mode and open the workbook.
3. Run CLI in Google Sheets mode and verify a new row in `Stories`.
4. Run `streamlit run app.py`.
5. Submit a valid idea and inspect the success preview.
6. Submit an empty idea and confirm the Vietnamese validation message.
