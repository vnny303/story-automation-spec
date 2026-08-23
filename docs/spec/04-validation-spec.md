# 04 — Validation Specification

## 1. Principle

Validation is deterministic application logic.

LLM output is never trusted simply because the API returned success.

Validation groups:

```text
INPUT
SCHEMA
CONTENT
RECORD
PERSISTENCE
```

## 2. Input Validation

| Rule ID | Issue | Detection | Action |
|---|---|---|---|
| IN-01 | Missing idea | `idea is None` | Reject |
| IN-02 | Empty idea | `idea.strip() == ""` | Reject |
| IN-03 | Too short | `< 5 chars` | Reject |
| IN-04 | Too long | `> 5000 chars` | Reject |

Failure:

```text
INPUT_INVALID
```

Do not call Gemini.

## 3. Schema Validation

Use Pydantic / structured output.

| Rule ID | Check | Failure |
|---|---|---|
| SC-01 | response parseable as StoryDraft | Regenerate |
| SC-02 | title is string | Regenerate |
| SC-03 | opening is string | Regenerate |
| SC-04 | chapters is list | Regenerate |
| SC-05 | chapter number is int | Regenerate |
| SC-06 | chapter title is string | Regenerate |
| SC-07 | chapter content is string | Regenerate |

## 4. Business Content Validation

| Rule ID | Requirement | Detection | On Fail |
|---|---|---|---|
| CNT-01 | Title exists | `title.strip() != ""` | Regenerate |
| CNT-02 | Opening exists | `opening.strip() != ""` | Regenerate |
| CNT-03 | Exactly 5 chapters | `len(chapters) == 5` | Regenerate |
| CNT-04 | Correct order | numbers == `[1,2,3,4,5]` | Regenerate |
| CNT-05 | Chapter title non-empty | all titles non-empty | Regenerate |
| CNT-06 | Chapter content non-empty | all contents non-empty | Regenerate |
| CNT-07 | No duplicate numbers | 5 unique numbers | Regenerate |

Do not hard-fail subjective properties such as:

- “interesting”;
- “engaging”;
- “creative enough”;
- “perfectly coherent”.

Those belong in prompt guidance, not deterministic validation.

## 5. Optional Soft Guards

Not required unless actual model outputs justify them:

- minimum opening length;
- minimum chapter length;
- language detection warning.

Do not add unnecessary strict requirements that were not requested.

## 6. Record Validation

Before persistence:

| Rule ID | Rule |
|---|---|
| REC-01 | `story_id` non-empty |
| REC-02 | `full_story` non-empty |
| REC-03 | `created_at` exists |
| REC-04 | chapter 1–5 all present |
| REC-05 | full_story built from validated components |

Failure means:

```text
INTERNAL_ERROR
```

Do not regenerate content for application-side record-builder bugs.

## 7. Persistence Validation

| Rule ID | Rule |
|---|---|
| PST-01 | storage accessible |
| PST-02 | target worksheet/file available or created according to repository policy |
| PST-03 | append succeeds |
| PST-04 | exactly one row appended |
| PST-05 | repository returns success result |

## 8. Content Regeneration

Recommended:

```text
MAX_GENERATION_ATTEMPTS = 2
```

Flow:

```text
Attempt 1
→ Validate
→ invalid
→ build validation feedback
→ Attempt 2
→ Validate
→ invalid
→ GENERATION_FAILED
```

Version 1 uses full regeneration, not partial chapter repair.

## 9. API Retry

Infrastructure retry is separate from content regeneration.

Transient examples:

- timeout;
- 429;
- 500;
- 502;
- 503;
- temporary network failure.

Recommended:

```text
MAX_API_ATTEMPTS = 3
BACKOFF = 1s → 2s → 4s
```

## 10. Validation Error Shape

Recommended internal structure:

```json
{
  "rule_id": "CNT-03",
  "message": "Expected exactly 5 chapters",
  "expected": 5,
  "actual": 4
}
```

A `StoryValidationError` may contain multiple errors.

## 11. Failure Behavior

| Failure | Retry? | Save? | Final Status |
|---|---:|---:|---|
| Invalid user input | No | No | `INPUT_INVALID` |
| Gemini transient failure | API retry | No | `LLM_API_FAILED` if exhausted |
| Invalid schema | Content regeneration | No | `GENERATION_FAILED` if exhausted |
| Missing chapter | Content regeneration | No | `GENERATION_FAILED` if exhausted |
| Empty content | Content regeneration | No | `GENERATION_FAILED` if exhausted |
| Record build bug | No | No | `INTERNAL_ERROR` |
| Google auth failure | No / mapped appropriately | No | `SAVE_FAILED` |
| Google transient failure | bounded retry | No until success | `SAVE_FAILED` if exhausted |
| Excel permission/lock | No | No | `SAVE_FAILED` |
| Successful append | — | Yes | `COMPLETED` |

## 12. Critical Invariant

Only a validated `StoryRecord` may reach persistence.

For every request:

```text
0 rows OR 1 complete row
```
