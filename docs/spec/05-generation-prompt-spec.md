# 05 — Generation & Prompt Specification

## 1. Purpose

Define how Gemini transforms a validated `StoryIdea` into a structured `StoryDraft`.

LLM responsibility:

```text
creative story generation only
```

Application responsibility:

- workflow control;
- validation;
- retries;
- Story ID;
- timestamp;
- full-story assembly;
- persistence.

## 2. Provider

Default:

```text
Google Gemini API
Model: gemini-2.5-flash
SDK: google-genai
```

Configuration:

```env
GEMINI_API_KEY=
LLM_MODEL=gemini-2.5-flash
```

## 3. Required Output Schema

```python
class Chapter(BaseModel):
    number: int
    title: str
    content: str

class StoryDraft(BaseModel):
    title: str
    opening: str
    chapters: list[Chapter]
```

Use Gemini structured output / JSON schema.

Do not rely on regex/Markdown heading parsing as the primary strategy.

## 4. Generation Rules

### GEN-01
Story must follow the user idea.

### GEN-02
Main story content must be written in Vietnamese.

### GEN-03
Generate a suitable story title.

### GEN-04
Generate an opening that introduces context and leads naturally into chapter 1.

### GEN-05
Generate exactly five chapters.

### GEN-06
Chapter numbers must be exactly:

```text
1, 2, 3, 4, 5
```

### GEN-07
Each chapter has a non-empty title.

### GEN-08
Each chapter has meaningful non-empty content.

Do not output placeholders such as:

- `...`
- `TBD`
- `Nội dung chương`
- `To be continued`

### GEN-09
Maintain continuity across chapters.

### GEN-10
Keep character names, roles, relationships, and major traits consistent.

### GEN-11
Prefer a complete mini-story arc:

```text
setup
→ development
→ conflict
→ climax
→ resolution
```

### GEN-12
No explanatory prose outside schema fields.

Do not write:

```text
Dưới đây là truyện bạn yêu cầu.
Hy vọng bạn thích.
```

## 5. Base System Instruction

Recommended semantic content:

```text
Bạn là hệ thống tạo nội dung truyện tiếng Việt.

Hãy phát triển ý tưởng người dùng thành một truyện có cấu trúc rõ ràng.

Yêu cầu bắt buộc:
- Viết nội dung chính bằng tiếng Việt.
- Tạo một tên truyện.
- Tạo một phần mở đầu.
- Tạo chính xác 5 chương.
- Số chương phải lần lượt là 1, 2, 3, 4, 5.
- Mỗi chương phải có title và content không rỗng.
- Các chương phải liên kết thành một cốt truyện nhất quán.
- Giữ nhất quán tên và vai trò nhân vật.
- Không thêm chương 6, bonus chapter hoặc epilogue thành chapter riêng.
- Không thêm lời giải thích ngoài dữ liệu story.
- Tuân thủ chính xác output schema.
```

## 6. User Prompt Template

```text
Ý tưởng truyện:

{idea}

Hãy phát triển ý tưởng trên thành một truyện hoàn chỉnh
theo tất cả yêu cầu và output schema đã cung cấp.
```

## 7. Regeneration Prompt

When validation fails:

```text
Ý tưởng truyện gốc:

{idea}

Lần tạo trước không vượt qua validation.

Các lỗi được phát hiện:

{validation_errors}

Hãy tạo lại TOÀN BỘ StoryDraft từ đầu.

Yêu cầu:
- sửa tất cả lỗi được liệt kê;
- vẫn tuân thủ ý tưởng gốc;
- trả về chính xác 5 chương;
- tuân thủ output schema;
- không trả về giải thích hoặc commentary.
```

## 8. Validation Feedback

Internal:

```json
[
  {
    "rule_id": "CNT-03",
    "message": "Expected exactly 5 chapters",
    "expected": 5,
    "actual": 4
  }
]
```

Prompt rendering:

```text
- CNT-03: Expected exactly 5 chapters; received 4.
```

## 9. Regeneration Strategy

Version 1:

```text
FULL REGENERATION
```

Do not generate only the missing chapter because it increases:

- continuity mismatch;
- style mismatch;
- merge complexity.

## 10. Attempt Policy

Content generation:

```text
maximum 2 attempts
```

Infrastructure API retry:

```text
maximum 3 attempts for transient errors
```

These are independent mechanisms.

## 11. Content Length

No strict word count is specified by the task.

Prompt may request meaningful chapter content, but the application should not invent aggressive word-count requirements.

## 12. Non-Goals

Do not add in v1:

- AI critic agent;
- multi-model voting;
- semantic quality grader;
- RAG;
- plagiarism detection;
- partial chapter repair;
- streaming content directly into the spreadsheet.
