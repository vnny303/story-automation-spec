from story_automation.domain.models import StoryRecord
from story_automation.storage.mapper import SpreadsheetMapper


def test_default_mapper_outputs_expected_header_and_row_order():
    record = StoryRecord(
        story_id="STORY-20260822-ABCDEF12",
        idea="Ý tưởng",
        title="Tiêu đề",
        opening="Mở đầu",
        chapter_1="Một",
        chapter_2="Hai",
        chapter_3="Ba",
        chapter_4="Bốn",
        chapter_5="Năm",
        full_story="Toàn truyện",
        created_at="2026-08-22T15:30:00+00:00",
    )
    mapper = SpreadsheetMapper()

    assert mapper.header == [
        "ID",
        "Idea",
        "Title",
        "Opening",
        "Chapter 1",
        "Chapter 2",
        "Chapter 3",
        "Chapter 4",
        "Chapter 5",
        "Full Story",
        "Created At",
    ]
    assert mapper.to_row(record) == [
        "STORY-20260822-ABCDEF12",
        "Ý tưởng",
        "Tiêu đề",
        "Mở đầu",
        "Một",
        "Hai",
        "Ba",
        "Bốn",
        "Năm",
        "Toàn truyện",
        "2026-08-22T15:30:00+00:00",
    ]
