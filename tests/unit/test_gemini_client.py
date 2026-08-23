from story_automation.domain.models import Chapter, StoryDraft
from story_automation.generation.gemini_client import GeminiClient


class FakeResponse:
    parsed = StoryDraft(
        title="Title",
        opening="Opening",
        chapters=[
            Chapter(number=1, title="One", content="Content one"),
            Chapter(number=2, title="Two", content="Content two"),
            Chapter(number=3, title="Three", content="Content three"),
            Chapter(number=4, title="Four", content="Content four"),
            Chapter(number=5, title="Five", content="Content five"),
        ],
    )


class FakeModels:
    def __init__(self):
        self.request = None

    def generate_content(self, **kwargs):
        self.request = kwargs
        return FakeResponse()


class FakeClient:
    def __init__(self):
        self.models = FakeModels()


def test_gemini_client_uses_structured_output_without_tools_or_afc():
    client = GeminiClient(api_key="test-key", model="gemini-test")
    fake_client = FakeClient()
    client.client = fake_client

    result = client.generate_story("Prompt")

    config = fake_client.models.request["config"]
    assert result.title == "Title"
    assert fake_client.models.request["model"] == "gemini-test"
    assert fake_client.models.request["contents"] == "Prompt"
    assert config.response_mime_type == "application/json"
    assert config.response_schema is StoryDraft
    assert config.tools is None
    assert config.tool_config is None
    assert config.automatic_function_calling.disable is True
