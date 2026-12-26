"""Tests for GeminiProvider with a stand-in for Google's SDK client (research.md R2, R3).

No network and no API key: the stand-in records what the provider sends and returns a pretend response
shaped like the SDK's. Error mapping (T026) and list_models (T036) are added later.
"""

from types import SimpleNamespace

from xophom.chat.cost import Prices
from xophom.llm.gemini import GeminiProvider
from xophom.llm.provider import build_provider
from xophom.llm.types import Message, Usage
from xophom.settings import Settings

MODEL = "gemini-helium"


# ---------- stand-in for google.genai.Client ----------


def make_response(text="Hello!", prompt_tokens=12, output_tokens=5, thought_tokens=None, usage=True):
    """A pretend SDK response with the same attribute names as the real one."""
    metadata = None
    if usage:
        metadata = SimpleNamespace(
            prompt_token_count=prompt_tokens,
            candidates_token_count=output_tokens,
            thoughts_token_count=thought_tokens,
        )
    return SimpleNamespace(text=text, usage_metadata=metadata)


class StandInModels:
    """Plays client.models: records each generate_content call and returns a fixed response."""

    def __init__(self, response):
        self.response = response
        self.calls = []

    def generate_content(self, *, model, contents, config=None):
        self.calls.append(SimpleNamespace(model=model, contents=contents, config=config))
        return self.response


class StandInClient:
    def __init__(self, response=None):
        self.models = StandInModels(response if response is not None else make_response())


def provider_with(response=None):
    client = StandInClient(response)
    return GeminiProvider(api_key="test-key-not-real", model=MODEL, client=client), client


def conversation():
    return [
        Message(role="user", text="My name is Sam"),
        Message(role="assistant", text="Hi Sam"),
        Message(role="user", text="What is my name?"),
    ]


def send(provider, messages=None, temperature=None, system_prompt=None):
    return provider.chat(messages or conversation(), temperature, system_prompt)


# ---------- what is sent to Google ----------


def test_sends_the_configured_model_id():
    provider, client = provider_with()
    send(provider)
    assert client.models.calls[0].model == MODEL


def test_sends_every_message_in_order_with_its_text():
    """The whole history goes out, oldest first (the Module 1 lesson, now at the real boundary)."""
    provider, client = provider_with()
    send(provider)
    contents = client.models.calls[0].contents
    assert [content.parts[0].text for content in contents] == ["My name is Sam", "Hi Sam", "What is my name?"]


def test_assistant_role_is_sent_as_gemini_model_role():
    """Gemini calls the AI's turns "model"; Xophom calls them "assistant" (research.md R3)."""
    provider, client = provider_with()
    send(provider)
    assert [content.role for content in client.models.calls[0].contents] == ["user", "model", "user"]


def test_temperature_is_passed_when_set():
    provider, client = provider_with()
    send(provider, temperature=0.7)
    assert client.models.calls[0].config.temperature == 0.7


def test_no_temperature_means_provider_default():
    """Edge case: None is left out, so Google uses its own default."""
    provider, client = provider_with()
    send(provider, temperature=None)
    assert client.models.calls[0].config.temperature is None


def test_system_prompt_is_sent_as_system_instruction():
    provider, client = provider_with()
    send(provider, system_prompt="Be brief.")
    assert client.models.calls[0].config.system_instruction == "Be brief."


def test_messages_list_is_not_changed():
    """Contract: the provider must not edit the conversation it was given."""
    provider, _ = provider_with()
    messages = conversation()
    before = list(messages)
    send(provider, messages)
    assert messages == before


# ---------- what comes back ----------


def test_reply_text_tokens_and_model_are_mapped():
    """Normal case: Google's answer becomes our Reply with our Usage."""
    provider, _ = provider_with(make_response(text="Your name is Sam.", prompt_tokens=152, output_tokens=48))
    reply = send(provider)
    assert reply.text == "Your name is Sam."
    assert reply.usage == Usage(input_tokens=152, output_tokens=48)
    assert reply.model == MODEL


def test_thinking_tokens_count_as_output():
    """Thinking tokens are billed like output, so they are added to the output count."""
    provider, _ = provider_with(make_response(output_tokens=48, thought_tokens=30))
    assert send(provider).usage.output_tokens == 78


def test_missing_usage_gives_unknown_counts():
    """Edge case: no usage data means "unknown", never an invented 0."""
    provider, _ = provider_with(make_response(usage=False))
    assert send(provider).usage == Usage()


def test_missing_single_count_gives_unknown():
    provider, _ = provider_with(make_response(prompt_tokens=None, output_tokens=None))
    assert send(provider).usage == Usage()


def test_no_text_in_response_gives_empty_reply():
    """Edge case: the SDK gives text=None when there is no answer; the session then reports it."""
    provider, _ = provider_with(make_response(text=None))
    assert send(provider).text == ""


# ---------- choosing the provider from settings ----------


def test_build_provider_makes_a_gemini_provider_from_settings():
    """At start-up, LLM_PROVIDER=gemini gives a GeminiProvider (creating it makes no network call)."""
    settings = Settings(provider="gemini", api_key="test-key-not-real", model=MODEL, prices=Prices())
    assert isinstance(build_provider(settings), GeminiProvider)
