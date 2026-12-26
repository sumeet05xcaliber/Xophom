"""Tests for GeminiProvider with a stand-in for Google's SDK client (research.md R2, R3).

No network and no API key: the stand-in records what the provider sends and returns a pretend response
shaped like the SDK's. Error mapping (T026) and list_models (T036) are added later.
"""

from types import SimpleNamespace

import httpx2
import pytest
from google.genai import errors as google_errors

from xophom.chat.cost import Prices
from xophom.llm import gemini as gemini_module
from xophom.llm.errors import (
    AuthError,
    ModelNotFoundError,
    ProviderError,
    ProviderNetworkError,
    RateLimitError,
)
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
    """Plays client.models: records each generate_content call and returns a fixed response (or fails)."""

    def __init__(self, response, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def generate_content(self, *, model, contents, config=None):
        self.calls.append(SimpleNamespace(model=model, contents=contents, config=config))
        if self.error is not None:
            raise self.error
        return self.response


class StandInClient:
    def __init__(self, response=None, error=None):
        self.models = StandInModels(response if response is not None else make_response(), error)


def provider_with(response=None, error=None):
    client = StandInClient(response, error)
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


# ---------- translating Google's errors into Xophom's (T026) ----------


def google_error(code, status, message, details=None):
    """Build the SDK's own error object the way it does from a real HTTP response."""
    body = {"error": {"code": code, "status": status, "message": message, "details": details or []}}
    error_class = google_errors.ClientError if code < 500 else google_errors.ServerError
    return error_class(code, body)


def failing_send(error):
    provider, _ = provider_with(error=error)
    return lambda: send(provider)


def test_429_per_day_becomes_daily_rate_limit():
    error = google_error(
        429,
        "RESOURCE_EXHAUSTED",
        "You exceeded your current quota.",
        [{"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]}],
    )
    with pytest.raises(RateLimitError) as caught:
        failing_send(error)()
    assert caught.value.limit == "per_day"


def test_429_per_minute_becomes_per_minute_rate_limit():
    error = google_error(
        429,
        "RESOURCE_EXHAUSTED",
        "Quota exceeded.",
        [{"violations": [{"quotaId": "GenerateRequestsPerMinutePerProjectPerModel-FreeTier"}]}],
    )
    with pytest.raises(RateLimitError) as caught:
        failing_send(error)()
    assert caught.value.limit == "per_minute"


def test_429_without_details_is_a_rate_limit_of_unknown_kind():
    """Edge case: Google did not say which limit, so we do not guess."""
    with pytest.raises(RateLimitError) as caught:
        failing_send(google_error(429, "RESOURCE_EXHAUSTED", "Too many requests."))()
    assert caught.value.limit is None


def test_404_becomes_model_not_found_with_the_model_id():
    with pytest.raises(ModelNotFoundError) as caught:
        failing_send(google_error(404, "NOT_FOUND", "models/gemini-helium is not found."))()
    assert caught.value.model == MODEL


@pytest.mark.parametrize(
    ("code", "status", "message"),
    [
        (400, "INVALID_ARGUMENT", "API key not valid. Please pass a valid API key."),
        (401, "UNAUTHENTICATED", "Request had invalid authentication credentials."),
        (403, "PERMISSION_DENIED", "Permission denied."),
    ],
)
def test_bad_key_becomes_auth_error(code, status, message):
    with pytest.raises(AuthError):
        failing_send(google_error(code, status, message))()


def test_other_400_becomes_provider_error_with_googles_message():
    """Failure case, e.g. the conversation is too long for the model."""
    error = google_error(400, "INVALID_ARGUMENT", "The input token count exceeds the maximum.")
    with pytest.raises(ProviderError, match="exceeds the maximum"):
        failing_send(error)()


def test_server_error_becomes_provider_error():
    with pytest.raises(ProviderError):
        failing_send(google_error(503, "UNAVAILABLE", "The model is overloaded."))()


def test_no_connection_becomes_network_error():
    with pytest.raises(ProviderNetworkError):
        failing_send(httpx2.ConnectError("Name or service not known"))()


def test_slow_reply_becomes_network_error_that_says_too_long():
    """A timeout is reported as a network problem that clearly says it took too long."""
    with pytest.raises(ProviderNetworkError, match="too long"):
        failing_send(httpx2.ReadTimeout("timed out"))()


def test_original_error_is_kept_for_debugging():
    """The Google error is attached as the cause, so a developer can still look at it."""
    original = google_error(503, "UNAVAILABLE", "Overloaded.")
    with pytest.raises(ProviderError) as caught:
        failing_send(original)()
    assert caught.value.__cause__ is original


def test_error_messages_never_contain_the_api_key():
    """FR-014: even if Google echoed the key back, it is hidden before the owner sees it."""
    error = google_error(400, "INVALID_ARGUMENT", "Bad request for key test-key-not-real.")
    with pytest.raises(ProviderError) as caught:
        failing_send(error)()
    assert "test-key-not-real" not in str(caught.value)


def test_bugs_in_our_own_code_are_not_hidden():
    """Only Google and network errors are translated; other exceptions pass through untouched."""
    with pytest.raises(ZeroDivisionError):
        failing_send(ZeroDivisionError())()


# ---------- timeout ----------


def test_real_client_is_created_with_a_timeout(monkeypatch):
    """A slow reply must end with an error instead of waiting forever (the SDK counts milliseconds)."""
    created = {}

    def fake_client(**kwargs):
        created.update(kwargs)
        return StandInClient()

    monkeypatch.setattr(gemini_module.genai, "Client", fake_client)
    GeminiProvider(api_key="test-key-not-real", model=MODEL, timeout_seconds=45)

    assert created["api_key"] == "test-key-not-real"
    assert created["http_options"].timeout == 45_000
