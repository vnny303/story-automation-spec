from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from story_automation.exceptions import WorkflowStatus


class StoryIdea(BaseModel):
    idea: str


class Chapter(BaseModel):
    number: int
    title: str
    content: str


class StoryDraft(BaseModel):
    title: str
    opening: str
    chapters: list[Chapter] = Field(default_factory=list)


class StoryRecord(BaseModel):
    story_id: str
    idea: str
    title: str
    opening: str
    chapter_1: str
    chapter_2: str
    chapter_3: str
    chapter_4: str
    chapter_5: str
    full_story: str
    created_at: str


class SaveResult(BaseModel):
    backend: str
    location: str
    rows_appended: int = 1
    worksheet: str | None = None
    resource_url: str | None = None


class CreateStoryResult(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    status: WorkflowStatus
    story_id: str | None = None
    storage_backend: str | None = None
    saved_location: str | None = None
    record: StoryRecord | None = None
    save_result: SaveResult | None = None
    message: str | None = None
