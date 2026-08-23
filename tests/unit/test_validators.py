import pytest

from story_automation.domain.models import Chapter, StoryDraft
from story_automation.domain.validators import (
    InputValidationError,
    StoryValidationError,
    validate_story_draft,
    validate_story_idea,
)
from story_automation.exceptions import WorkflowStatus


def make_draft(chapters=None, opening="Mở đầu có nội dung."):
    return StoryDraft(
        title="Tiêu đề truyện",
        opening=opening,
        chapters=chapters
        if chapters is not None
        else [
            Chapter(number=1, title="Chương một", content="Nội dung một."),
            Chapter(number=2, title="Chương hai", content="Nội dung hai."),
            Chapter(number=3, title="Chương ba", content="Nội dung ba."),
            Chapter(number=4, title="Chương bốn", content="Nội dung bốn."),
            Chapter(number=5, title="Chương năm", content="Nội dung năm."),
        ],
    )


def rule_ids(exc):
    return {issue.rule_id for issue in exc.value.issues}


def test_valid_story_draft_passes_with_exactly_five_ordered_chapters():
    validate_story_draft(make_draft())


def test_four_chapters_fails_count_validation():
    with pytest.raises(StoryValidationError) as exc:
        validate_story_draft(make_draft(chapters=make_draft().chapters[:4]))

    assert "CNT-03" in rule_ids(exc)


def test_six_chapters_fails_count_validation():
    chapters = make_draft().chapters + [
        Chapter(number=6, title="Chương sáu", content="Nội dung sáu.")
    ]

    with pytest.raises(StoryValidationError) as exc:
        validate_story_draft(make_draft(chapters=chapters))

    assert "CNT-03" in rule_ids(exc)


def test_empty_opening_fails_content_validation():
    with pytest.raises(StoryValidationError) as exc:
        validate_story_draft(make_draft(opening="   "))

    assert "CNT-02" in rule_ids(exc)


def test_empty_chapter_content_fails_content_validation():
    chapters = make_draft().chapters
    chapters[2] = Chapter(number=3, title="Chương ba", content=" ")

    with pytest.raises(StoryValidationError) as exc:
        validate_story_draft(make_draft(chapters=chapters))

    assert "CNT-06" in rule_ids(exc)


def test_duplicate_chapter_number_fails_validation():
    chapters = [
        Chapter(number=1, title="Một", content="Nội dung."),
        Chapter(number=2, title="Hai", content="Nội dung."),
        Chapter(number=2, title="Hai nữa", content="Nội dung."),
        Chapter(number=4, title="Bốn", content="Nội dung."),
        Chapter(number=5, title="Năm", content="Nội dung."),
    ]

    with pytest.raises(StoryValidationError) as exc:
        validate_story_draft(make_draft(chapters=chapters))

    assert "CNT-07" in rule_ids(exc)


def test_wrong_chapter_order_fails_validation():
    chapters = [
        Chapter(number=1, title="Một", content="Nội dung."),
        Chapter(number=3, title="Ba", content="Nội dung."),
        Chapter(number=2, title="Hai", content="Nội dung."),
        Chapter(number=4, title="Bốn", content="Nội dung."),
        Chapter(number=5, title="Năm", content="Nội dung."),
    ]

    with pytest.raises(StoryValidationError) as exc:
        validate_story_draft(make_draft(chapters=chapters))

    assert "CNT-04" in rule_ids(exc)


@pytest.mark.parametrize("idea", [None, "", "   ", "abc", "x" * 5001])
def test_invalid_story_idea_is_rejected(idea):
    with pytest.raises(StoryValidationError):
        validate_story_idea(idea)


def test_invalid_story_idea_reports_input_invalid_status():
    with pytest.raises(InputValidationError) as exc:
        validate_story_idea("")

    assert exc.value.status == WorkflowStatus.INPUT_INVALID
