# 03 — Data Contract

## 1. Data Flow

```text
StoryIdea
   ↓
LLM
   ↓
StoryDraft
   ↓ validation
StoryRecord
   ↓ selected repository
SpreadsheetMapper
   ↓ mapping
Spreadsheet Row
```

## 2. StoryIdea

```json
{
  "idea": "Một câu chuyện tu tiên..."
}
```

Fields:

| Field | Type | Required | Owner |
|---|---|---:|---|
| `idea` | string | Yes | User |

Rules:

- non-null;
- non-empty after trim;
- recommended length: 5–5000 characters.

## 3. Chapter

```json
{
  "number": 1,
  "title": "Kẻ bị ruồng bỏ",
  "content": "..."
}
```

Fields:

| Field | Type | Required |
|---|---|---:|
| `number` | int | Yes |
| `title` | string | Yes |
| `content` | string | Yes |

## 4. StoryDraft

LLM-owned generated object.

```json
{
  "title": "Kẻ Không Linh Căn",
  "opening": "...",
  "chapters": [
    {"number": 1, "title": "...", "content": "..."},
    {"number": 2, "title": "...", "content": "..."},
    {"number": 3, "title": "...", "content": "..."},
    {"number": 4, "title": "...", "content": "..."},
    {"number": 5, "title": "...", "content": "..."}
  ]
}
```

Fields:

| Field | Type | Required | Owner |
|---|---|---:|---|
| `title` | string | Yes | LLM |
| `opening` | string | Yes | LLM |
| `chapters` | `list[Chapter]` | Yes | LLM |

LLM must not create:

- `story_id`;
- `created_at`;
- `full_story`.

## 5. StoryRecord

Application-approved persistence object.

```json
{
  "story_id": "STORY-20260822-A81F23C4",
  "idea": "Một câu chuyện tu tiên...",
  "title": "Kẻ Không Linh Căn",
  "opening": "...",
  "chapter_1": "...",
  "chapter_2": "...",
  "chapter_3": "...",
  "chapter_4": "...",
  "chapter_5": "...",
  "full_story": "...",
  "created_at": "2026-08-22T22:00:00+07:00"
}
```

Fields:

| Field | Owner |
|---|---|
| `story_id` | Application |
| `idea` | User |
| `title` | LLM |
| `opening` | LLM |
| `chapter_1` | LLM |
| `chapter_2` | LLM |
| `chapter_3` | LLM |
| `chapter_4` | LLM |
| `chapter_5` | LLM |
| `full_story` | Application |
| `created_at` | Application |

## 6. Story ID

Recommended format:

```text
STORY-{YYYYMMDD}-{SHORT_UUID}
```

Example:

```text
STORY-20260822-A81F23C4
```

Reasons:

- no need to read existing spreadsheet rows;
- works with both Excel and Google Sheets;
- low collision risk;
- simple to debug.

## 7. Full Story

`full_story` must be assembled deterministically from validated components:

```text
TITLE

MỞ ĐẦU

{opening}

CHƯƠNG 1: {chapter_1_title}

{chapter_1_content}

...

CHƯƠNG 5: {chapter_5_title}

{chapter_5_content}
```

Do not call the LLM again to generate `full_story`.

## 8. Internal Spreadsheet Schema

Recommended default:

| ID | Idea | Title | Opening | Chapter 1 | Chapter 2 | Chapter 3 | Chapter 4 | Chapter 5 | Full Story | Created At |
|---|---|---|---|---|---|---|---|---|---|---|

## 9. Spreadsheet Mapping Boundary

Core application must not assume a fixed external template.

Use:

```text
StoryRecord
→ SpreadsheetMapper
→ Row
```

If evaluator template is instead:

| ID | Truyện đầy đủ 5 chương | Mở đầu |
|---|---|---|

only the mapper should change:

```text
story_id  → ID
full_story → Truyện đầy đủ 5 chương
opening → Mở đầu
```

Generation and validation logic must remain unchanged.
