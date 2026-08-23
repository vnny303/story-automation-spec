from __future__ import annotations

import google.auth
import gspread

from story_automation.domain.models import SaveResult, StoryRecord
from story_automation.exceptions import GoogleSheetsError
from story_automation.storage.datetime_values import google_sheets_created_at_value
from story_automation.storage.mapper import SpreadsheetMapper

GOOGLE_SHEETS_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
ALL_CELL_RANGE = "A:K"
DATA_CELL_RANGE = "2:1000"
CREATED_AT_RANGE = "K:K"
BASE_FONT = "Times New Roman"
BASE_FONT_SIZE = 13
DATA_ROW_HEIGHT = 110
GOOGLE_COLUMN_WIDTHS = {
    0: 190,
    1: 300,
    2: 220,
    3: 380,
    4: 420,
    5: 420,
    6: 420,
    7: 420,
    8: 420,
    9: 520,
    10: 200,
}


class GoogleSheetsStoryRepository:
    def __init__(
        self,
        *,
        sheet_id: str,
        worksheet_name: str,
        mapper: SpreadsheetMapper | None = None,
    ):
        self.sheet_id = sheet_id
        self.worksheet_name = worksheet_name
        self.mapper = mapper or SpreadsheetMapper()

    def append(self, record: StoryRecord) -> SaveResult:
        try:
            credentials, _ = google.auth.default(scopes=GOOGLE_SHEETS_SCOPES)
            client = gspread.authorize(credentials)
            spreadsheet = client.open_by_key(self.sheet_id)
            worksheet = self._get_or_create_worksheet(spreadsheet)
            existing_rows = len(worksheet.get_all_values())
            if existing_rows == 0:
                worksheet.append_row(self.mapper.header, value_input_option="RAW")
                existing_rows = 1
            self._apply_formatting(spreadsheet, worksheet)
            worksheet.append_row(self._row_for_append(record), value_input_option="RAW")
            new_rows = len(worksheet.get_all_values())
        except Exception as exc:
            raise GoogleSheetsError(f"Google Sheets append failed: {exc}") from exc

        rows_appended = new_rows - existing_rows
        if rows_appended != 1:
            raise GoogleSheetsError(
                f"Expected one appended Google Sheets row, got {rows_appended}"
            )

        return SaveResult(
            backend="google_sheets",
            location=self.sheet_id,
            rows_appended=rows_appended,
            worksheet=self.worksheet_name,
            resource_url=f"https://docs.google.com/spreadsheets/d/{self.sheet_id}/edit",
        )

    def _get_or_create_worksheet(self, spreadsheet):
        try:
            return spreadsheet.worksheet(self.worksheet_name)
        except gspread.WorksheetNotFound:
            return spreadsheet.add_worksheet(
                title=self.worksheet_name,
                rows=100,
                cols=len(self.mapper.header),
            )

    def _row_for_append(self, record: StoryRecord) -> list:
        row = self.mapper.to_row(record)
        row[-1] = google_sheets_created_at_value(record.created_at)
        return row

    def _apply_formatting(self, spreadsheet, worksheet) -> None:
        worksheet.format(
            ALL_CELL_RANGE,
            {"textFormat": {"fontFamily": BASE_FONT, "fontSize": BASE_FONT_SIZE}},
        )
        worksheet.format(
            "1:1",
            {
                "textFormat": {
                    "fontFamily": BASE_FONT,
                    "fontSize": BASE_FONT_SIZE,
                    "bold": True,
                },
                "horizontalAlignment": "CENTER",
                "verticalAlignment": "MIDDLE",
                "backgroundColor": {"red": 0.85, "green": 0.92, "blue": 0.97},
            },
        )
        worksheet.freeze(rows=1)
        worksheet.set_basic_filter()
        worksheet.format(
            DATA_CELL_RANGE,
            {"wrapStrategy": "WRAP", "verticalAlignment": "TOP"},
        )
        worksheet.format(
            CREATED_AT_RANGE,
            {"numberFormat": {"type": "DATE_TIME", "pattern": "dd/mm/yyyy hh:mm:ss"}},
        )
        spreadsheet.batch_update(
            {
                "requests": self._column_width_requests(worksheet)
                + self._row_height_requests(worksheet),
            }
        )

    def _column_width_requests(self, worksheet) -> list[dict]:
        return [
                    {
                        "updateDimensionProperties": {
                            "range": {
                                "sheetId": worksheet.id,
                                "dimension": "COLUMNS",
                                "startIndex": index,
                                "endIndex": index + 1,
                            },
                            "properties": {"pixelSize": width},
                            "fields": "pixelSize",
                        }
                    }
                    for index, width in GOOGLE_COLUMN_WIDTHS.items()
                ]

    def _row_height_requests(self, worksheet) -> list[dict]:
        return [
            {
                "updateDimensionProperties": {
                    "range": {
                        "sheetId": worksheet.id,
                        "dimension": "ROWS",
                        "startIndex": 0,
                        "endIndex": 1,
                    },
                    "properties": {"pixelSize": 34},
                    "fields": "pixelSize",
                }
            },
            {
                "updateDimensionProperties": {
                    "range": {
                        "sheetId": worksheet.id,
                        "dimension": "ROWS",
                        "startIndex": 1,
                        "endIndex": 1000,
                    },
                    "properties": {"pixelSize": DATA_ROW_HEIGHT},
                    "fields": "pixelSize",
                }
            },
        ]
