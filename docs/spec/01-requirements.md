# 01 — Requirements

## 1. Objective

Build a simple chatbot, agent, or tool that:

1. accepts a Vietnamese story idea/topic from the user;
2. automatically generates story content in the required structure;
3. validates the generated content;
4. automatically appends the final result as exactly one new row to Google Sheets or Excel.

Minimum business workflow:

```text
User Idea
→ Content Generation
→ Validation
→ Save to Spreadsheet
```

## 2. Input

A Vietnamese story idea or topic.

Examples:

- Ngôn tình tổng tài, nữ chính là bác sĩ.
- Một thiếu niên không có linh căn nhưng có thể hấp thụ sức mạnh từ yêu thú.
- Hành động, trinh thám, khoa học viễn tưởng hoặc thể loại khác.

### Input rules

- Required.
- Must not be empty or whitespace-only.
- Recommended technical limit: 5–5000 characters.

## 3. Output

The system must produce a story containing:

- Story title.
- Opening.
- Exactly 5 chapters.
- Full story assembled from validated components.
- Application-generated Story ID.
- Created timestamp.

The final output must be persisted to a spreadsheet.

## 4. Required Deliverables

- Source code or workflow file.
- Setup and run instructions.
- Demo video.

## 5. Supported Storage

At least one of:

- Google Sheets.
- Excel.

Target implementation supports both with runtime storage selection.

## 6. Core Functional Requirements

### FR-01
User can submit a Vietnamese story idea.

### FR-02
System generates story content automatically using an LLM.

### FR-03
Generated story must contain an opening and exactly five chapters.

### FR-04
System validates generated content before persistence.

### FR-05
Invalid generated content must never be written to the spreadsheet.

### FR-06
Invalid generation may be regenerated with a bounded retry policy.

### FR-07
Application creates Story ID, timestamp, and full-story representation deterministically.

### FR-08
Successful workflow appends exactly one complete spreadsheet row.

### FR-09
Save failure must not be reported as workflow success.

### FR-10
Storage backend can be switched at runtime without changing core business logic.

## 7. Non-Functional Requirements

- Reusable.
- Deterministic control flow.
- Easy to test.
- Easy to debug.
- Easy to hand over.
- Reasonable to implement within a short coding-test timeframe.
- No unnecessary framework complexity.
- Secrets must not be committed to source control.

## 8. Recommended Stack

- Python 3.12
- Google Gemini API
- Model: `gemini-2.5-flash`
- `google-genai`
- Pydantic v2
- Tenacity
- `gspread` or Google Sheets API
- `openpyxl`
- pytest
- Streamlit for optional/simple UI

## 9. Non-Goals

Do not add unless requirements change:

- LangGraph.
- LangChain.
- Temporal.
- Kafka.
- Redis.
- Celery.
- Database.
- Multi-agent workflow.
- RAG.
- Web crawling.
- Human approval workflow.
- Authentication system.
