from __future__ import annotations

from story_automation.domain.models import StoryDraft
from story_automation.exceptions import ValidationIssue
from story_automation.generation.prompt_builder import PromptBuilder


class StoryGenerator:
    def __init__(self, client, prompt_builder: PromptBuilder | None = None):
        self.client = client
        self.prompt_builder = prompt_builder or PromptBuilder()

    def generate(
        self,
        idea: str,
        validation_feedback: list[ValidationIssue] | None = None,
    ) -> StoryDraft:
        if validation_feedback:
            prompt = self.prompt_builder.build_regeneration_prompt(
                idea,
                validation_feedback,
            )
        else:
            prompt = self.prompt_builder.build_initial_prompt(idea)
        return self.client.generate_story(prompt)
