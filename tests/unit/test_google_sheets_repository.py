from story_automation.domain.models import StoryRecord
from story_automation.storage.google_sheets import (
    GOOGLE_SHEETS_SCOPES,
    GoogleSheetsStoryRepository,
)
from story_automation.storage.mapper import SpreadsheetMapper


def make_record():
    return StoryRecord(
        story_id="STORY-20260823-ABCDEF12",
        idea="Ý tưởng",
        title="Tiêu đề",
        opening="Mở đầu",
        chapter_1="Một",
        chapter_2="Hai",
        chapter_3="Ba",
        chapter_4="Bốn",
        chapter_5="Năm",
        full_story="Toàn truyện",
        created_at="2026-08-23T10:00:00+07:00",
    )


class FakeWorksheet:
    def __init__(self):
        self.get_calls = 0
        self.appended_rows = []
        self.formats = []
        self.freeze_calls = []
        self.filter_calls = []
        self.id = 12345

    def get_all_values(self):
        self.get_calls += 1
        if self.get_calls == 1:
            return [SpreadsheetMapper.header]
        return [SpreadsheetMapper.header, self.appended_rows[0]]

    def append_row(self, row, value_input_option):
        self.appended_rows.append(row)
        self.value_input_option = value_input_option

    def format(self, ranges, cell_format):
        self.formats.append((ranges, cell_format))

    def freeze(self, rows=None, cols=None):
        self.freeze_calls.append((rows, cols))

    def set_basic_filter(self, name=None):
        self.filter_calls.append(name)


class FakeSpreadsheet:
    def __init__(self, worksheet):
        self.worksheet_obj = worksheet
        self.opened_worksheet_name = None
        self.batch_updates = []

    def worksheet(self, name):
        self.opened_worksheet_name = name
        return self.worksheet_obj

    def batch_update(self, body):
        self.batch_updates.append(body)


class FakeClient:
    def __init__(self, spreadsheet):
        self.spreadsheet = spreadsheet
        self.opened_key = None

    def open_by_key(self, key):
        self.opened_key = key
        return self.spreadsheet


def test_google_repository_uses_adc_and_appends_exactly_one_record_row(monkeypatch):
    calls = {}
    credentials = object()
    worksheet = FakeWorksheet()
    spreadsheet = FakeSpreadsheet(worksheet)
    client = FakeClient(spreadsheet)

    def fake_default(scopes):
        calls["scopes"] = scopes
        return credentials, "project-id"

    def fake_authorize(received_credentials):
        calls["credentials"] = received_credentials
        return client

    monkeypatch.setattr("story_automation.storage.google_sheets.google.auth.default", fake_default)
    monkeypatch.setattr("story_automation.storage.google_sheets.gspread.authorize", fake_authorize)

    result = GoogleSheetsStoryRepository(
        sheet_id="sheet-123",
        worksheet_name="Stories",
        mapper=SpreadsheetMapper(),
    ).append(make_record())

    assert calls["scopes"] == GOOGLE_SHEETS_SCOPES
    assert calls["credentials"] is credentials
    assert client.opened_key == "sheet-123"
    assert spreadsheet.opened_worksheet_name == "Stories"
    assert worksheet.appended_rows[0][:10] == SpreadsheetMapper().to_row(make_record())[:10]
    assert isinstance(worksheet.appended_rows[0][10], float)
    assert worksheet.value_input_option == "RAW"
    assert (
        "A:K",
        {"textFormat": {"fontFamily": "Times New Roman", "fontSize": 13}},
    ) in worksheet.formats
    assert (
        "1:1",
        {
            "textFormat": {
                "fontFamily": "Times New Roman",
                "fontSize": 13,
                "bold": True,
            },
            "horizontalAlignment": "CENTER",
            "verticalAlignment": "MIDDLE",
            "backgroundColor": {"red": 0.85, "green": 0.92, "blue": 0.97},
        },
    ) in worksheet.formats
    assert (
        "2:1000",
        {"wrapStrategy": "WRAP", "verticalAlignment": "TOP"},
    ) in worksheet.formats
    assert (
        "K:K",
        {"numberFormat": {"type": "DATE_TIME", "pattern": "dd/mm/yyyy hh:mm:ss"}},
    ) in worksheet.formats
    assert worksheet.freeze_calls == [(1, None)]
    assert worksheet.filter_calls == [None]
    assert any(
        request.get("updateDimensionProperties")
        for body in spreadsheet.batch_updates
        for request in body["requests"]
    )
    assert any(
        request.get("updateDimensionProperties", {}).get("properties", {}).get("pixelSize")
        == 110
        for body in spreadsheet.batch_updates
        for request in body["requests"]
    )
    assert result.backend == "google_sheets"
    assert result.rows_appended == 1
    assert result.resource_url == "https://docs.google.com/spreadsheets/d/sheet-123/edit"
