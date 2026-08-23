import re
from datetime import datetime, timezone

from story_automation.domain.models import Chapter, StoryDraft
from story_automation.domain.record_builder import build_story_record


def test_build_story_record_generates_id_timestamp_chapters_and_full_story():
    draft = StoryDraft(
        title="Ngọn Núi Sao",
        opening="Một đứa trẻ tìm thấy ánh sáng lạ.",
        chapters=[
            Chapter(number=1, title="Khởi đầu", content="Lan bước vào rừng."),
            Chapter(number=2, title="Dấu vết", content="Lan gặp người dẫn đường."),
            Chapter(number=3, title="Bão đêm", content="Cả nhóm vượt qua thử thách."),
            Chapter(number=4, title="Cửa đá", content="Bí mật được mở ra."),
            Chapter(number=5, title="Bình minh", content="Lan trở về với câu trả lời."),
        ],
    )
    now = datetime(2026, 8, 22, 15, 30, tzinfo=timezone.utc)

    record = build_story_record("Một truyện phiêu lưu", draft, now=now)

    assert re.fullmatch(r"STORY-20260822-[0-9A-F]{8}", record.story_id)
    assert record.created_at == "2026-08-22T15:30:00+00:00"
    assert record.chapter_1 == "Lan bước vào rừng."
    assert record.chapter_5 == "Lan trở về với câu trả lời."
    assert record.full_story == (
        "Ngọn Núi Sao\n\n"
        "MỞ ĐẦU\n\n"
        "Một đứa trẻ tìm thấy ánh sáng lạ.\n\n"
        "CHƯƠNG 1: Khởi đầu\n\n"
        "Lan bước vào rừng.\n\n"
        "CHƯƠNG 2: Dấu vết\n\n"
        "Lan gặp người dẫn đường.\n\n"
        "CHƯƠNG 3: Bão đêm\n\n"
        "Cả nhóm vượt qua thử thách.\n\n"
        "CHƯƠNG 4: Cửa đá\n\n"
        "Bí mật được mở ra.\n\n"
        "CHƯƠNG 5: Bình minh\n\n"
        "Lan trở về với câu trả lời."
    )
