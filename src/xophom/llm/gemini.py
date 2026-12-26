"""GeminiProvider: talks to Google Gemini through the official google-genai SDK."""

from typing import Any

import httpx2
from google import genai
from google.genai import errors as google_errors
from google.genai import types

from xophom.llm.errors import (
    AuthError,
    LLMError,
    ModelNotFoundError,
    ProviderError,
    ProviderNetworkError,
    RateLimitError,
)
from xophom.llm.types import Message, Reply, Usage

GEMINI_ROLES = {"user": "user", "assistant": "model"}
DEFAULT_TIMEOUT_SECONDS = 60


class GeminiProvider:
    def __init__(
        self,
        api_key: str,
        model: str,
        client: Any = None,
        timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        if client is None:
            # The SDK counts the timeout in milliseconds. Without one, a stuck request waits forever.
            options = types.HttpOptions(timeout=timeout_seconds * 1000)
            client = genai.Client(api_key=api_key, http_options=options)
        self._client = client
        self._model = model
        self._api_key = api_key
        self._timeout_seconds = timeout_seconds

    def chat(self, messages: list[Message], temperature: float | None, system_prompt: str | None) -> Reply:
        contents = []
        for message in messages:
            gemini_role = GEMINI_ROLES[message.role]
            contents.append(types.Content(role=gemini_role, parts=[types.Part(text=message.text)]))

        config = types.GenerateContentConfig(temperature=temperature, system_instruction=system_prompt)

        try:
            response = self._client.models.generate_content(
                model=self._model, contents=contents, config=config
            )
        except (google_errors.APIError, httpx2.TransportError) as error:
            raise self._translate(error) from error

        return Reply(text=response.text or "", usage=_usage_from(response), model=self._model)

    def list_models(self) -> list[str]:
        raise NotImplementedError("list_models is added in T038")

    def _translate(self, error: Exception) -> LLMError:
        """Turn a Google SDK or network error into one of Xophom's own errors (research.md R5)."""
        if isinstance(error, httpx2.TimeoutException):
            return ProviderNetworkError(
                f"Gemini took too long to answer (over {self._timeout_seconds} seconds)."
            )
        if isinstance(error, httpx2.TransportError):
            return ProviderNetworkError("Could not reach Gemini.")

        message = self._hide_key(error.message or str(error))
        if error.code == 429:
            return RateLimitError(limit=_which_limit(error), message=message)
        if error.code == 404:
            return ModelNotFoundError(model=self._model)
        if error.code in (401, 403) or (error.code == 400 and "api key" in message.lower()):
            return AuthError(message)
        return ProviderError(f"Gemini error {error.code}: {message}")

    def _hide_key(self, text: str) -> str:
        """Never let the API key reach the screen, even if Google repeats it back (FR-014)."""
        return text.replace(self._api_key, "***") if self._api_key else text


def _usage_from(response: Any) -> Usage:
    """Read token counts from Google's response; None means Google did not say."""
    metadata = response.usage_metadata
    if metadata is None:
        return Usage()

    output_tokens = metadata.candidates_token_count
    if output_tokens is not None and metadata.thoughts_token_count:
        output_tokens = output_tokens + metadata.thoughts_token_count

    return Usage(input_tokens=metadata.prompt_token_count, output_tokens=output_tokens)


def _which_limit(error: Any) -> str | None:
    """Look for PerDay / PerMinute in Google's quota details. None if Google did not say."""
    text = str(error.details).lower()
    if "perday" in text:
        return "per_day"
    if "perminute" in text:
        return "per_minute"
    return None
