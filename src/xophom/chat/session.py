"""ChatSession: keeps the conversation and sends all of it to the LLM on every turn."""

from xophom.llm.provider import LLMProvider
from xophom.llm.types import Message, Reply

DEFAULT_SYSTEM_PROMPT = "You are Xophom, a helpful personal assistant. Keep answers short and clear."


class EmptyReplyError(Exception):
    """The model answered with no text."""


class ChatSession:
    def __init__(self, provider: LLMProvider, system_prompt: str = DEFAULT_SYSTEM_PROMPT) -> None:
        self.provider = provider
        self.system_prompt = system_prompt
        self.history: list[Message] = []
        self.temperature: float | None = None

    def send(self, text: str) -> Reply:
        user_message = Message(role="user", text=text)
        request = self.history + [user_message]

        reply = self.provider.chat(request, self.temperature, self.system_prompt)

        if not reply.text.strip():
            raise EmptyReplyError("The model sent an empty reply.")

        self.history.append(user_message)
        self.history.append(Message(role="assistant", text=reply.text))
        return reply

    def reset(self) -> None:
        """Forget the conversation."""
        self.history = []
