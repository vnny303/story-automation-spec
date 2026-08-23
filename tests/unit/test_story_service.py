import pytest

from story_automation.domain.models import Chapter, SaveResult, StoryDraft
from story_automation.exceptions import (
    GenerationFailedError,
    LLMResponseError,
    StorageError,
    StoryValidationError,
    WorkflowStatus,
)
from story_automation.services.story_service import StoryService


def valid_draft():
    return StoryDraft(
        title="The Fire Keeper",
        opening="An finds a talking flame.",
        chapters=[
            Chapter(number=1, title="Ash", content="An finds a red coal."),
            Chapter(number=2, title="Call", content="The flame leads An away."),
            Chapter(number=3, title="Pass", content="An faces the fire hunter."),
            Chapter(number=4, title="Temple", content="The truth is revealed."),
            Chapter(number=5, title="Dawn", content="An saves the village."),
        ],
    )


def invalid_draft():
    draft = valid_draft()
    return StoryDraft(title=draft.title, opening="", chapters=draft.chapters[:4])


class FakeGenerator:
    def __init__(self, drafts):
        self.drafts = list(drafts)
        self.calls = []

    def generate(self, idea, validation_feedback=None):
        self.calls.append((idea, validation_feedback))
        next_result = self.drafts.pop(0)
        if isinstance(next_result, Exception):
            raise next_result
        return next_result


class FakeRepository:
    def __init__(self, backend="excel", fail=False):
        self.backend = backend
        self.fail = fail
        self.records = []

    def append(self, record):
        if self.fail:
            raise StorageError("cannot save")
        self.records.append(record)
        return SaveResult(
            backend=self.backend,
            location="data/stories.xlsx" if self.backend == "excel" else "sheet-id",
            rows_appended=1,
            worksheet="Stories",
        )


def make_service(generator, repositories=None):
    return StoryService(
        generator=generator,
        repositories=repositories or {"excel": FakeRepository()},
    )


def test_happy_path_generates_once_persists_once_and_returns_completed():
    generator = FakeGenerator([valid_draft()])
    repository = FakeRepository()
    service = make_service(generator, {"excel": repository})

    result = service.create_story("A fantasy story idea", storage_backend="excel")

    assert result.status == WorkflowStatus.COMPLETED
    assert len(generator.calls) == 1
    assert len(repository.records) == 1
    assert result.story_id == repository.records[0].story_id


def test_invalid_first_draft_regenerates_with_feedback_then_persists_valid_record():
    generator = FakeGenerator([invalid_draft(), valid_draft()])
    repository = FakeRepository()
    service = make_service(generator, {"excel": repository})

    result = service.create_story("A fantasy story idea", storage_backend="excel")

    assert result.status == WorkflowStatus.COMPLETED
    assert len(generator.calls) == 2
    assert isinstance(generator.calls[1][1], list)
    assert len(repository.records) == 1


def test_unparseable_llm_response_regenerates_as_content_failure():
    generator = FakeGenerator([LLMResponseError("bad schema"), valid_draft()])
    repository = FakeRepository()
    service = make_service(generator, {"excel": repository})

    result = service.create_story("A fantasy story idea", storage_backend="excel")

    assert result.status == WorkflowStatus.COMPLETED
    assert len(generator.calls) == 2
    assert len(repository.records) == 1


def test_two_invalid_drafts_raise_generation_failed_and_do_not_persist():
    generator = FakeGenerator([invalid_draft(), invalid_draft()])
    repository = FakeRepository()
    service = make_service(generator, {"excel": repository})

    with pytest.raises(GenerationFailedError):
        service.create_story("A fantasy story idea", storage_backend="excel")

    assert len(generator.calls) == 2
    assert repository.records == []


def test_persistence_failure_is_not_reported_as_completed():
    generator = FakeGenerator([valid_draft()])
    repository = FakeRepository(fail=True)
    service = make_service(generator, {"excel": repository})

    with pytest.raises(StorageError):
        service.create_story("A fantasy story idea", storage_backend="excel")


def test_invalid_input_does_not_call_generation_or_persistence():
    generator = FakeGenerator([valid_draft()])
    repository = FakeRepository()
    service = make_service(generator, {"excel": repository})

    with pytest.raises(StoryValidationError):
        service.create_story("   ", storage_backend="excel")

    assert generator.calls == []
    assert repository.records == []


def test_selected_excel_repository_is_used_and_google_is_not_called():
    generator = FakeGenerator([valid_draft()])
    excel_repository = FakeRepository(backend="excel")
    google_repository = FakeRepository(backend="google_sheets")
    service = make_service(
        generator,
        {"excel": excel_repository, "google_sheets": google_repository},
    )

    result = service.create_story("A fantasy story idea", storage_backend="excel")

    assert result.storage_backend == "excel"
    assert len(excel_repository.records) == 1
    assert google_repository.records == []


def test_selected_google_repository_is_used_and_excel_is_not_called():
    generator = FakeGenerator([valid_draft()])
    excel_repository = FakeRepository(backend="excel")
    google_repository = FakeRepository(backend="google_sheets")
    service = make_service(
        generator,
        {"excel": excel_repository, "google_sheets": google_repository},
    )

    result = service.create_story("A fantasy story idea", storage_backend="google_sheets")

    assert result.storage_backend == "google_sheets"
    assert excel_repository.records == []
    assert len(google_repository.records) == 1


def test_invalid_backend_fails_before_generation_or_persistence():
    generator = FakeGenerator([valid_draft()])
    excel_repository = FakeRepository(backend="excel")
    service = make_service(generator, {"excel": excel_repository})

    with pytest.raises(StorageError, match="Unsupported storage backend"):
        service.create_story("A fantasy story idea", storage_backend="abc")

    assert generator.calls == []
    assert excel_repository.records == []
