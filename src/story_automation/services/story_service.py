from __future__ import annotations

import logging
from uuid import uuid4

from story_automation.domain.models import CreateStoryResult
from story_automation.domain.record_builder import build_story_record
from story_automation.domain.validators import (
    validate_story_draft,
    validate_story_idea,
    validate_story_record,
)
from story_automation.exceptions import (
    GenerationFailedError,
    LLMResponseError,
    StorageError,
    StoryValidationError,
    ValidationIssue,
    WorkflowStatus,
)
from story_automation.storage.base import StoryRepository

MAX_GENERATION_ATTEMPTS = 2


class StoryService:
    def __init__(
        self,
        *,
        generator,
        repositories: dict[str, StoryRepository],
        logger: logging.Logger | None = None,
    ):
        self.generator = generator
        self.repositories = repositories
        self.logger = logger or logging.getLogger(__name__)

    def create_story(
        self,
        idea_text: str | None,
        *,
        storage_backend: str,
    ) -> CreateStoryResult:
        run_id = str(uuid4())
        self._log("story_request_received", run_id)

        try:
            backend = self._normalize_storage_backend(storage_backend)
            idea = validate_story_idea(idea_text)
            self._log("input_validated", run_id)

            validation_feedback = None
            for attempt in range(1, MAX_GENERATION_ATTEMPTS + 1):
                self._log("generation_started", run_id, attempt=attempt)
                try:
                    draft = self.generator.generate(idea, validation_feedback)
                except LLMResponseError as exc:
                    validation_feedback = [
                        ValidationIssue(
                            "SC-01",
                            "Response was not parseable as StoryDraft",
                            expected="StoryDraft schema",
                            actual=str(exc),
                        )
                    ]
                    self._log(
                        "validation_failed",
                        run_id,
                        attempt=attempt,
                        issues=["SC-01"],
                    )
                    if attempt == MAX_GENERATION_ATTEMPTS:
                        self._log("workflow_failed", run_id, status=WorkflowStatus.GENERATION_FAILED)
                        raise GenerationFailedError(str(exc)) from exc
                    continue
                self._log("generation_completed", run_id, attempt=attempt)

                try:
                    validate_story_draft(draft)
                except StoryValidationError as exc:
                    validation_feedback = exc.issues
                    self._log(
                        "validation_failed",
                        run_id,
                        attempt=attempt,
                        issues=[issue.rule_id for issue in exc.issues],
                    )
                    if attempt == MAX_GENERATION_ATTEMPTS:
                        self._log("workflow_failed", run_id, status=WorkflowStatus.GENERATION_FAILED)
                        raise GenerationFailedError(str(exc)) from exc
                    continue

                self._log("validation_passed", run_id, attempt=attempt)
                record = build_story_record(idea, draft)
                validate_story_record(record)
                self._log("record_built", run_id, story_id=record.story_id)
                repository = self._select_repository(backend)
                self._log("persistence_started", run_id, story_id=record.story_id)
                save_result = repository.append(record)
                self._log(
                    "persistence_completed",
                    run_id,
                    story_id=record.story_id,
                    location=save_result.location,
                )
                self._log("workflow_completed", run_id, story_id=record.story_id)
                return CreateStoryResult(
                    status=WorkflowStatus.COMPLETED,
                    story_id=record.story_id,
                    storage_backend=save_result.backend,
                    saved_location=save_result.location,
                    record=record,
                    save_result=save_result,
                    message="Story generated, validated, and saved.",
                )

            raise GenerationFailedError("Story generation did not produce a valid draft.")
        except Exception:
            self._log("workflow_failed", run_id)
            raise

    def _log(self, event: str, run_id: str, **extra) -> None:
        self.logger.info(event, extra={"run_id": run_id, **extra})

    def _normalize_storage_backend(self, storage_backend: str) -> str:
        backend = storage_backend.strip().lower()
        if backend not in self.repositories:
            raise StorageError(f"Unsupported storage backend: {storage_backend}")
        return backend

    def _select_repository(self, storage_backend: str) -> StoryRepository:
        try:
            return self.repositories[storage_backend]
        except KeyError as exc:
            raise StorageError(f"Unsupported storage backend: {storage_backend}") from exc
