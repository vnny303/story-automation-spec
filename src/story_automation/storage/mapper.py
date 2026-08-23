from __future__ import annotations

from story_automation.domain.models import StoryRecord


class SpreadsheetMapper:
    header = [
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

    def to_row(self, record: StoryRecord) -> list[str]:
        return [
            record.story_id,
            record.idea,
            record.title,
            record.opening,
            record.chapter_1,
            record.chapter_2,
            record.chapter_3,
            record.chapter_4,
            record.chapter_5,
            record.full_story,
            record.created_at,
        ]
