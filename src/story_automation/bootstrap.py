from __future__ import annotations

from story_automation.config import Settings
from story_automation.generation.gemini_client import GeminiClient
from story_automation.generation.generator import StoryGenerator
from story_automation.services.story_service import StoryService
from story_automation.storage.excel import ExcelStoryRepository
from story_automation.storage.google_sheets import GoogleSheetsStoryRepository
from story_automation.storage.mapper import SpreadsheetMapper


def create_repositories(
    settings: Settings,
    *,
    include_google: bool = True,
):
    mapper = SpreadsheetMapper()
    settings.validate_storage_backend("excel")
    repositories = {
        "excel": ExcelStoryRepository(
            file_path=settings.excel_file_path,
            sheet_name=settings.excel_sheet_name,
            mapper=mapper,
        ),
    }
    if include_google:
        settings.validate_storage_backend("google_sheets")
        repositories["google_sheets"] = GoogleSheetsStoryRepository(
            sheet_id=settings.google_sheet_id,
            worksheet_name=settings.google_worksheet_name,
            mapper=mapper,
        )
    return repositories


def create_story_service(settings: Settings | None = None) -> StoryService:
    settings = settings or Settings()
    settings.validate_llm()
    repositories = create_repositories(settings)
    client = GeminiClient(api_key=settings.gemini_api_key, model=settings.llm_model)
    generator = StoryGenerator(client)
    return StoryService(generator=generator, repositories=repositories)


def create_story_service_for_backend(
    storage_backend: str,
    settings: Settings | None = None,
) -> StoryService:
    settings = settings or Settings()
    settings.validate_llm()
    backend = settings.normalize_storage_backend(storage_backend)
    repositories = create_repositories(settings, include_google=backend == "google_sheets")
    return StoryService(
        generator=StoryGenerator(GeminiClient(api_key=settings.gemini_api_key, model=settings.llm_model)),
        repositories=repositories,
    )
