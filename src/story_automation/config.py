from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from story_automation.exceptions import LLMConnectionError, StorageError


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = Field(default="development", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    llm_model: str = Field(default="gemini-2.5-flash", alias="LLM_MODEL")
    google_auth_mode: str = Field(default="adc", alias="GOOGLE_AUTH_MODE")
    google_sheet_id: str = Field(default="", alias="GOOGLE_SHEET_ID")
    google_worksheet_name: str = Field(default="Stories", alias="GOOGLE_WORKSHEET_NAME")
    excel_file_path: str = Field(default="data/stories.xlsx", alias="EXCEL_FILE_PATH")
    excel_sheet_name: str = Field(default="Stories", alias="EXCEL_SHEET_NAME")

    @field_validator("google_auth_mode", mode="before")
    @classmethod
    def normalize_choice(cls, value: str) -> str:
        return value.strip().lower() if isinstance(value, str) else value

    def validate_llm(self) -> None:
        if not self.gemini_api_key.strip():
            raise LLMConnectionError("GEMINI_API_KEY is required.")
        if not self.llm_model.strip():
            raise LLMConnectionError("LLM_MODEL is required.")

    def normalize_storage_backend(self, storage_backend: str) -> str:
        backend = storage_backend.strip().lower()
        if backend not in {"excel", "google_sheets"}:
            raise StorageError(f"Unsupported storage backend: {storage_backend}")
        return backend

    def validate_storage_backend(self, storage_backend: str) -> None:
        backend = self.normalize_storage_backend(storage_backend)
        if backend == "excel":
            if not self.excel_file_path.strip():
                raise StorageError("EXCEL_FILE_PATH is required for Excel storage.")
            if not self.excel_sheet_name.strip():
                raise StorageError("EXCEL_SHEET_NAME is required for Excel storage.")
            return

        if backend == "google_sheets":
            if self.google_auth_mode != "adc":
                raise StorageError(
                    "GOOGLE_AUTH_MODE must be 'adc' when Google Sheets is selected."
                )
            if not self.google_sheet_id.strip():
                raise StorageError("GOOGLE_SHEET_ID is required for Google Sheets storage.")
            if not self.google_worksheet_name.strip():
                raise StorageError(
                    "GOOGLE_WORKSHEET_NAME is required for Google Sheets storage."
                )
            return
