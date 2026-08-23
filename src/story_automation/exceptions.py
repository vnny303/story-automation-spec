from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class WorkflowStatus(StrEnum):
    INPUT_INVALID = "INPUT_INVALID"
    LLM_API_FAILED = "LLM_API_FAILED"
    GENERATION_FAILED = "GENERATION_FAILED"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    SAVE_FAILED = "SAVE_FAILED"
    COMPLETED = "COMPLETED"


@dataclass(frozen=True)
class ValidationIssue:
    rule_id: str
    message: str
    expected: Any | None = None
    actual: Any | None = None


class StoryAutomationError(Exception):
    status: WorkflowStatus = WorkflowStatus.INTERNAL_ERROR


class StoryValidationError(StoryAutomationError):
    status = WorkflowStatus.GENERATION_FAILED

    def __init__(self, issues: list[ValidationIssue]):
        self.issues = issues
        super().__init__("; ".join(issue.message for issue in issues))


class InputValidationError(StoryValidationError):
    status = WorkflowStatus.INPUT_INVALID


class LLMError(StoryAutomationError):
    status = WorkflowStatus.LLM_API_FAILED


class LLMConnectionError(LLMError):
    pass


class LLMResponseError(LLMError):
    pass


class GenerationFailedError(StoryAutomationError):
    status = WorkflowStatus.GENERATION_FAILED


class RecordBuildError(StoryAutomationError):
    status = WorkflowStatus.INTERNAL_ERROR


class StorageError(StoryAutomationError):
    status = WorkflowStatus.SAVE_FAILED


class GoogleSheetsError(StorageError):
    pass


class ExcelStorageError(StorageError):
    pass
