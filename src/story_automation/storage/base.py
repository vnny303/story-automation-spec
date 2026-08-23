from __future__ import annotations

from typing import Protocol

from story_automation.domain.models import SaveResult, StoryRecord


class StoryRepository(Protocol):
    def append(self, record: StoryRecord) -> SaveResult:
        ...
