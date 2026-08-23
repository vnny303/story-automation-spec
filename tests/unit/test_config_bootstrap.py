import pytest

from story_automation.bootstrap import create_repositories
from story_automation.config import Settings
from story_automation.exceptions import StorageError
from story_automation.storage.excel import ExcelStoryRepository
from story_automation.storage.google_sheets import GoogleSheetsStoryRepository


def test_excel_settings_validate_without_google_or_gemini_credentials(tmp_path):
    settings = Settings(
        excel_file_path=str(tmp_path / "stories.xlsx"),
        excel_sheet_name="Stories",
        gemini_api_key="test-key",
    )

    settings.validate_storage_backend("excel")


def test_google_settings_fail_fast_without_sheet_id():
    settings = Settings(
        google_auth_mode="adc",
        google_sheet_id="",
        google_worksheet_name="Stories",
        gemini_api_key="test-key",
    )

    with pytest.raises(StorageError, match="GOOGLE_SHEET_ID"):
        settings.validate_storage_backend("google_sheets")


def test_google_settings_validate_with_adc_without_credentials_file():
    settings = Settings(
        google_auth_mode="adc",
        google_sheet_id="test-sheet",
        google_worksheet_name="Stories",
        gemini_api_key="test-key",
    )

    settings.validate_storage_backend("google_sheets")


def test_google_settings_reject_unsupported_auth_mode():
    settings = Settings(
        google_auth_mode="service_account",
        google_sheet_id="test-sheet",
        google_worksheet_name="Stories",
        gemini_api_key="test-key",
    )

    with pytest.raises(StorageError, match="GOOGLE_AUTH_MODE must be 'adc'"):
        settings.validate_storage_backend("google_sheets")


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("google_sheets", "google_sheets"),
        ("excel", "excel"),
        (" google_sheets ", "google_sheets"),
        ("EXCEL", "excel"),
    ],
)
def test_storage_backend_values_are_normalized_to_allowed_canonical_values(
    value,
    expected,
):
    settings = Settings(gemini_api_key="test-key")

    assert settings.normalize_storage_backend(value) == expected


def test_invalid_storage_backend_is_rejected():
    settings = Settings(gemini_api_key="test-key")

    with pytest.raises(StorageError, match="Unsupported storage backend"):
        settings.normalize_storage_backend("abc")


def test_create_repositories_returns_both_available_repositories(tmp_path):
    settings = Settings(
        excel_file_path=str(tmp_path / "stories.xlsx"),
        excel_sheet_name="Stories",
        google_auth_mode="adc",
        google_sheet_id="test-sheet",
        google_worksheet_name="Stories",
        gemini_api_key="test-key",
    )

    repositories = create_repositories(settings)

    assert isinstance(repositories["excel"], ExcelStoryRepository)
    assert isinstance(repositories["google_sheets"], GoogleSheetsStoryRepository)


def test_create_repositories_does_not_require_google_config_for_excel_only(tmp_path):
    settings = Settings(
        excel_file_path=str(tmp_path / "stories.xlsx"),
        excel_sheet_name="Stories",
        google_sheet_id="",
        gemini_api_key="test-key",
    )

    repositories = create_repositories(settings, include_google=False)

    assert isinstance(repositories["excel"], ExcelStoryRepository)
    assert "google_sheets" not in repositories
