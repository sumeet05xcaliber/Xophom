"""GeminiProvider: talks to Google Gemini through the official google-genai SDK."""

from typing import Any

from google import genai
from google.genai import types

from xophom.llm.types import Message, Reply, Usage

GEMINI_ROLES = {"user": "user", "assistant": "model"}


class GeminiProvider:
    def __init__(self, api_key: str, model: str, client: Any = None) -> None:
        if client is None:
            client = genai.Client(api_key=api_key)
        self._client = client
        self._model = model

    def chat(self, messages: list[Message], temperature: float | None, system_prompt: str | None) -> Reply:
        contents = []
        for message in messages:
            gemini_role = GEMINI_ROLES[message.role]
            contents.append(types.Content(role=gemini_role, parts=[types.Part(text=message.text)]))

        config = types.GenerateContentConfig(temperature=temperature, system_instruction=system_prompt)

        response = self._client.models.generate_content(model=self._model, contents=contents, config=config)

        return Reply(text=response.text or "", usage=_usage_from(response), model=self._model)

    def list_models(self) -> list[str]:
        raise NotImplementedError("list_models is added in T038")


def _usage_from(response: Any) -> Usage:
    """Read token counts from Google's response; None means Google did not say."""
    metadata = response.usage_metadata
    if metadata is None:
        return Usage()

    output_tokens = metadata.candidates_token_count
    if output_tokens is not None and metadata.thoughts_token_count:
        output_tokens = output_tokens + metadata.thoughts_token_count

    return Usage(input_tokens=metadata.prompt_token_count, output_tokens=output_tokens)
