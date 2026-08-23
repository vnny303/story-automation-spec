# 02 — Business Workflow

## 1. Core Workflow

```text
User Idea + Storage Selection
   ↓
Input Validation
   ↓
Structured Content Generation
   ↓
Schema + Business Validation
   ↓
Invalid? ── Yes ──→ Controlled Regeneration
   ↓ No
Build Final StoryRecord
   ↓
Save to Spreadsheet
   ↓
Verify Write
   ↓
Completed
```

Minimum required workflow remains:

```text
User Idea
→ Content Generation
→ Validation
→ Save to Spreadsheet
```

## 2. Step 1 — User Idea

Actor: User.

Input:

```json
{
  "idea": "Một thiếu niên không có linh căn nhưng có thể hấp thụ sức mạnh từ yêu thú."
}
```

Rules:

- Idea is required.
- Empty/whitespace-only input is rejected.
- Invalid input stops the workflow.
- Gemini must not be called for invalid input.
- Spreadsheet must not be touched for invalid input.

## 3. Step 2 — Content Generation

Actor: AI Content Generator.

Input:

- validated user idea.

Output:

```text
StoryDraft
├── title
├── opening
└── chapters
    ├── 1
    ├── 2
    ├── 3
    ├── 4
    └── 5
```

LLM is responsible only for creative content.

LLM does not create:

- Story ID.
- Created timestamp.
- Full story field.
- Spreadsheet row.
- Workflow status.

## 4. Step 3 — Validation

Validation is the quality gate.

Minimum validation:

- title is non-empty;
- opening is non-empty;
- exactly 5 chapters;
- chapter numbers exactly `[1,2,3,4,5]`;
- chapter titles are non-empty;
- chapter contents are non-empty;
- output matches the expected schema.

### Valid

```text
StoryDraft
→ Validation PASS
→ Build StoryRecord
```

### Invalid

```text
StoryDraft
→ Validation FAIL
→ Regenerate complete StoryDraft
→ Validate again
```

Recommended maximum content generation attempts:

```text
2
```

If still invalid:

```text
GENERATION_FAILED
```

No spreadsheet write occurs.

## 5. Step 4 — Build Final StoryRecord

Application deterministically creates:

- `story_id`;
- `created_at`;
- flattened chapter fields;
- `full_story`.

LLM is not called here.

## 6. Step 5 — Save to Spreadsheet

Input:

```text
Validated StoryRecord
```

Operation:

```text
append exactly one new row
```

Supported repositories:

- Google Sheets.
- Excel.

## 7. Completion Rule

A request is `COMPLETED` only when:

```text
input valid
AND generation successful
AND validation passed
AND StoryRecord built
AND persistence successful
AND exactly one row appended
```

## 8. Failure Paths

### Input Failure

```text
Invalid Idea
→ INPUT_INVALID
→ Stop
```

### LLM Infrastructure Failure

```text
Gemini API transient error
→ bounded retry
→ exhausted?
→ LLM_API_FAILED
```

### Content Failure

```text
API success
→ StoryDraft invalid
→ bounded full regeneration
→ exhausted?
→ GENERATION_FAILED
```

### Persistence Failure

```text
StoryRecord valid
→ save fails
→ SAVE_FAILED
```

Save failure is not success.

## 9. Critical Invariant

No generated content may be persisted before validation succeeds.

The persistence layer must receive only application-approved `StoryRecord` objects.

## 10. Business Atomicity

For one successful request:

```text
0 row OR 1 complete row
```

Never:

- partial chapter rows;
- one row per chapter;
- incomplete story row;
- invalid draft row.
