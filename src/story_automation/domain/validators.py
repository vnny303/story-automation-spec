from __future__ import annotations

from typing import Any

from story_automation.domain.models import StoryDraft, StoryRecord
from story_automation.exceptions import (
    InputValidationError,
    StoryValidationError,
    ValidationIssue,
)

EXPECTED_CHAPTER_NUMBERS = [1, 2, 3, 4, 5]
MIN_IDEA_LENGTH = 5
MAX_IDEA_LENGTH = 5000


def validate_story_idea(idea: str | None) -> str:
    issues: list[ValidationIssue] = []

    if idea is None:
        issues.append(ValidationIssue("IN-01", "Story idea is required"))
    elif idea.strip() == "":
        issues.append(ValidationIssue("IN-02", "Story idea must not be empty"))
    else:
        stripped = idea.strip()
        if len(stripped) < MIN_IDEA_LENGTH:
            issues.append(
                ValidationIssue(
                    "IN-03",
                    "Story idea is too short",
                    expected=f">= {MIN_IDEA_LENGTH}",
                    actual=len(stripped),
                )
            )
        if len(stripped) > MAX_IDEA_LENGTH:
            issues.append(
                ValidationIssue(
                    "IN-04",
                    "Story idea is too long",
                    expected=f"<= {MAX_IDEA_LENGTH}",
                    actual=len(stripped),
                )
            )

    if issues:
        raise InputValidationError(issues)
    return idea.strip()


def validate_story_draft(draft: StoryDraft) -> None:
    issues: list[ValidationIssue] = []

    if not draft.title.strip():
        issues.append(ValidationIssue("CNT-01", "Title must not be empty"))
    if not draft.opening.strip():
        issues.append(ValidationIssue("CNT-02", "Opening must not be empty"))

    chapter_count = len(draft.chapters)
    if chapter_count != 5:
        issues.append(
            ValidationIssue(
                "CNT-03",
                "Expected exactly 5 chapters",
                expected=5,
                actual=chapter_count,
            )
        )

    numbers = [chapter.number for chapter in draft.chapters]
    if numbers != EXPECTED_CHAPTER_NUMBERS:
        issues.append(
            ValidationIssue(
                "CNT-04",
                "Chapter numbers must be exactly [1, 2, 3, 4, 5]",
                expected=EXPECTED_CHAPTER_NUMBERS,
                actual=numbers,
            )
        )
    if len(set(numbers)) != len(numbers):
        issues.append(
            ValidationIssue(
                "CNT-07",
                "Chapter numbers must not contain duplicates",
                expected="unique chapter numbers",
                actual=numbers,
            )
        )

    for chapter in draft.chapters:
        if not chapter.title.strip():
            issues.append(
                ValidationIssue(
                    "CNT-05",
                    f"Chapter {chapter.number} title must not be empty",
                    expected="non-empty title",
                    actual=chapter.title,
                )
            )
        if not chapter.content.strip():
            issues.append(
                ValidationIssue(
                    "CNT-06",
                    f"Chapter {chapter.number} content must not be empty",
                    expected="non-empty content",
                    actual=chapter.content,
                )
            )

    if issues:
        raise StoryValidationError(issues)


def validate_story_record(record: StoryRecord) -> None:
    required_fields: dict[str, Any] = {
        "story_id": record.story_id,
        "full_story": record.full_story,
        "created_at": record.created_at,
        "chapter_1": record.chapter_1,
        "chapter_2": record.chapter_2,
        "chapter_3": record.chapter_3,
        "chapter_4": record.chapter_4,
        "chapter_5": record.chapter_5,
    }
    issues = [
        ValidationIssue("REC-01", f"{field} must not be empty")
        for field, value in required_fields.items()
        if not str(value).strip()
    ]

    if issues:
        raise StoryValidationError(issues)
