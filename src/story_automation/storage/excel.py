from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from story_automation.domain.models import SaveResult, StoryRecord
from story_automation.exceptions import ExcelStorageError
from story_automation.storage.datetime_values import excel_created_at_value
from story_automation.storage.mapper import SpreadsheetMapper

EXCEL_COLUMN_WIDTHS = {
    "A": 28,
    "B": 40,
    "C": 30,
    "D": 55,
    "E": 65,
    "F": 65,
    "G": 65,
    "H": 65,
    "I": 65,
    "J": 80,
    "K": 24,
}
HEADER_HEIGHT = 32
DATA_ROW_HEIGHT = 110
BASE_FONT = "Times New Roman"
BASE_FONT_SIZE = 13
HEADER_FILL = "FFD9EAF7"


class ExcelStoryRepository:
    def __init__(
        self,
        *,
        file_path: str | Path,
        sheet_name: str,
        mapper: SpreadsheetMapper | None = None,
    ):
        self.file_path = Path(file_path)
        self.sheet_name = sheet_name
        self.mapper = mapper or SpreadsheetMapper()

    def append(self, record: StoryRecord) -> SaveResult:
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self._raise_if_locked()
            workbook = self._load_or_create_workbook()
            sheet = self._get_or_create_sheet(workbook)
            before = sheet.max_row
            sheet.append(self._row_for_append(record))
            self._apply_formatting(sheet)
            workbook.save(self.file_path)
            after = sheet.max_row
        except OSError as exc:
            raise ExcelStorageError(f"Excel write failed: {exc}") from exc

        rows_appended = after - before
        if rows_appended != 1:
            raise ExcelStorageError(
                f"Expected one appended Excel row, got {rows_appended}"
            )

        return SaveResult(
            backend="excel",
            location=str(self.file_path),
            rows_appended=rows_appended,
            worksheet=self.sheet_name,
        )

    def _raise_if_locked(self) -> None:
        lock_path = self.file_path.with_name(f"~${self.file_path.name}")
        if lock_path.exists():
            raise ExcelStorageError(
                f"Excel workbook appears to be open or locked: {self.file_path}. "
                "Close the workbook in Excel and try again."
            )

    def _load_or_create_workbook(self):
        if self.file_path.exists():
            return load_workbook(self.file_path)
        workbook = Workbook()
        default_sheet = workbook.active
        if default_sheet.title != self.sheet_name:
            default_sheet.title = self.sheet_name
        return workbook

    def _get_or_create_sheet(self, workbook):
        if self.sheet_name in workbook.sheetnames:
            sheet = workbook[self.sheet_name]
        else:
            sheet = workbook.create_sheet(self.sheet_name)
        if sheet.max_row == 1 and all(cell.value is None for cell in sheet[1]):
            sheet.append(self.mapper.header)
            sheet.delete_rows(1)
        elif sheet.max_row == 0:
            sheet.append(self.mapper.header)
        elif [cell.value for cell in sheet[1]] != self.mapper.header:
            sheet.insert_rows(1)
            for index, value in enumerate(self.mapper.header, start=1):
                sheet.cell(row=1, column=index, value=value)
        return sheet

    def _row_for_append(self, record: StoryRecord) -> list:
        row = self.mapper.to_row(record)
        row[-1] = excel_created_at_value(record.created_at)
        return row

    def _apply_formatting(self, sheet) -> None:
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = f"A1:{get_column_letter(len(self.mapper.header))}1"
        sheet.row_dimensions[1].height = HEADER_HEIGHT

        for cell in sheet[1]:
            cell.font = Font(name=BASE_FONT, size=BASE_FONT_SIZE, bold=True)
            cell.fill = PatternFill(fill_type="solid", fgColor=HEADER_FILL)
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for column, width in EXCEL_COLUMN_WIDTHS.items():
            sheet.column_dimensions[column].width = width

        for row in sheet.iter_rows(min_row=2, max_row=sheet.max_row):
            sheet.row_dimensions[row[0].row].height = DATA_ROW_HEIGHT
            for cell in row:
                cell.font = Font(name=BASE_FONT, size=BASE_FONT_SIZE)
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for cell in sheet["K"][1:]:
            cell.number_format = "dd/mm/yyyy hh:mm:ss"
