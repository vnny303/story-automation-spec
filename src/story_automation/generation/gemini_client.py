from __future__ import annotations

import json

from google import genai
from google.genai import types
from pydantic import ValidationError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from story_automation.domain.models import StoryDraft
from story_automation.exceptions import LLMConnectionError, LLMResponseError


class GeminiClient:
    def __init__(self, *, api_key: str, model: str):
        if not api_key.strip():
            raise LLMConnectionError("GEMINI_API_KEY is required.")
        self.model = model
        self.client = genai.Client(api_key=api_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        retry=retry_if_exception_type(LLMConnectionError),
        reraise=True,
    )
    def generate_story(self, prompt: str) -> StoryDraft:
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=StoryDraft,
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(
                        disable=True
                    ),
                ),
            )
        except Exception as exc:
            raise LLMConnectionError(f"Gemini API request failed: {exc}") from exc

        try:
            if getattr(response, "parsed", None) is not None:
                return StoryDraft.model_validate(response.parsed)
            return StoryDraft.model_validate_json(response.text)
        except (ValidationError, json.JSONDecodeError, TypeError) as exc:
            raise LLMResponseError(f"Gemini response did not match StoryDraft: {exc}") from exc
