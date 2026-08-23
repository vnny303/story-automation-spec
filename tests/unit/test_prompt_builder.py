from story_automation.exceptions import ValidationIssue
from story_automation.generation.prompt_builder import PromptBuilder


def test_initial_prompt_contains_idea_and_required_structure():
    prompt = PromptBuilder().build_initial_prompt("Một thiếu niên học kiếm thuật.")

    assert "Một thiếu niên học kiếm thuật." in prompt
    assert "chính xác 5 chương" in prompt
    assert "1, 2, 3, 4, 5" in prompt
    assert "output schema" in prompt


def test_regeneration_prompt_renders_validation_feedback():
    prompt = PromptBuilder().build_regeneration_prompt(
        "Một thiếu niên học kiếm thuật.",
        [
            ValidationIssue(
                "CNT-03",
                "Expected exactly 5 chapters",
                expected=5,
                actual=4,
            )
        ],
    )

    assert "Lần tạo trước không vượt qua validation" in prompt
    assert "- CNT-03: Expected exactly 5 chapters; expected 5; received 4." in prompt
    assert "tạo lại TOÀN BỘ StoryDraft" in prompt
