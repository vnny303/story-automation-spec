from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from story_automation.domain.models import StoryDraft, StoryRecord


def build_story_record(
    idea: str,
    draft: StoryDraft,
    *,
    now: datetime | None = None,
) -> StoryRecord:
    created_at = now or datetime.now().astimezone()
    story_id = f"STORY-{created_at:%Y%m%d}-{uuid4().hex[:8].upper()}"
    ordered_chapters = sorted(draft.chapters, key=lambda chapter: chapter.number)
    chapter_content = {chapter.number: chapter.content.strip() for chapter in ordered_chapters}
    full_story = _build_full_story(draft, ordered_chapters)

    return StoryRecord(
        story_id=story_id,
        idea=idea.strip(),
        title=draft.title.strip(),
        opening=draft.opening.strip(),
        chapter_1=chapter_content[1],
        chapter_2=chapter_content[2],
        chapter_3=chapter_content[3],
        chapter_4=chapter_content[4],
        chapter_5=chapter_content[5],
        full_story=full_story,
        created_at=created_at.isoformat(timespec="seconds"),
    )


def _build_full_story(draft: StoryDraft, chapters: list) -> str:
    parts = [draft.title.strip(), "", "MỞ ĐẦU", "", draft.opening.strip()]
    for chapter in chapters:
        parts.extend(
            [
                "",
                f"CHƯƠNG {chapter.number}: {chapter.title.strip()}",
                "",
                chapter.content.strip(),
            ]
        )
    return "\n".join(parts)
