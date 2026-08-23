import pytest
from datetime import datetime
from openpyxl import load_workbook

from story_automation.domain.models import StoryRecord
from story_automation.storage.excel import ExcelStoryRepository
from story_automation.storage.mapper import SpreadsheetMapper


@pytest.mark.integration
def test_excel_repository_creates_workbook_header_and_appends_exactly_one_row(tmp_path):
    file_path = tmp_path / "stories.xlsx"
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

    result = ExcelStoryRepository(
        file_path=file_path,
        sheet_name="Stories",
        mapper=SpreadsheetMapper(),
    ).append(record)

    workbook = load_workbook(file_path)
    sheet = workbook["Stories"]
    assert result.rows_appended == 1
    assert result.backend == "excel"
    assert sheet.max_row == 2
    assert [cell.value for cell in sheet[1]] == SpreadsheetMapper.header
    assert [cell.value for cell in sheet[2]][:10] == SpreadsheetMapper().to_row(record)[:10]
    assert sheet["K2"].value == datetime(2026, 8, 22, 15, 30)
    assert sheet.freeze_panes == "A2"
    assert sheet.auto_filter.ref == "A1:K1"
    assert sheet["A1"].font.bold is True
    assert sheet["A1"].font.name == "Times New Roman"
    assert sheet["A1"].font.sz == 13
    assert sheet["A1"].alignment.horizontal == "center"
    assert sheet["A1"].alignment.vertical == "center"
    assert sheet["A1"].fill.fgColor.rgb == "FFD9EAF7"
    assert 30 <= sheet.row_dimensions[1].height <= 35
    assert 100 <= sheet.row_dimensions[2].height <= 120
    assert sheet["A2"].font.name == "Times New Roman"
    assert sheet["A2"].font.sz == 13
    assert sheet["B2"].alignment.wrap_text is True
    assert sheet["B2"].alignment.vertical == "top"
    assert sheet["K2"].number_format == "dd/mm/yyyy hh:mm:ss"
    assert sheet.column_dimensions["J"].width >= 75
    assert sheet.column_dimensions["K"].width == 24


@pytest.mark.integration
def test_excel_repository_reports_locked_workbook_when_excel_lock_file_exists(tmp_path):
    file_path = tmp_path / "stories.xlsx"
    lock_path = tmp_path / "~$stories.xlsx"
    lock_path.write_text("locked", encoding="utf-8")
    record = StoryRecord(
        story_id="STORY-20260822-LOCKED",
        idea="Idea",
        title="Title",
        opening="Opening",
        chapter_1="One",
        chapter_2="Two",
        chapter_3="Three",
        chapter_4="Four",
        chapter_5="Five",
        full_story="Full story",
        created_at="2026-08-22T15:30:00+00:00",
    )

    with pytest.raises(Exception, match="open or locked"):
        ExcelStoryRepository(
            file_path=file_path,
            sheet_name="Stories",
            mapper=SpreadsheetMapper(),
        ).append(record)
