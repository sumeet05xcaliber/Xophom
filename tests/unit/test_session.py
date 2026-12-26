"""Tests for ChatSession: the conversation history and the chat call (data-model.md ChatSession)."""

import pytest

from xophom.chat.session import ChatSession, EmptyReplyError
from xophom.llm.errors import RateLimitError
from xophom.llm.fake import FakeProvider
from xophom.llm.types import Message


def test_first_send_passes_only_the_new_message():
    """Normal case: with no history yet, the request holds just what the user typed."""
    fake = FakeProvider(replies=["Hi Sam!"])
    session = ChatSession(provider=fake)

    session.send("My name is Sam")

    assert fake.calls[0].messages == [Message(role="user", text="My name is Sam")]


def test_send_returns_the_reply():
    """The caller gets back the model's reply, so the terminal can print it."""
    fake = FakeProvider(replies=["Hi Sam!"])
    session = ChatSession(provider=fake)

    reply = session.send("My name is Sam")

    assert reply.text == "Hi Sam!"


def test_second_send_includes_the_whole_history_in_order():
    """The core lesson: the model only "remembers" because every earlier message is sent again."""
    fake = FakeProvider(replies=["Hi Sam!", "Your name is Sam."])
    session = ChatSession(provider=fake)

    session.send("My name is Sam")
    session.send("What is my name?")

    assert fake.calls[1].messages == [
        Message(role="user", text="My name is Sam"),
        Message(role="assistant", text="Hi Sam!"),
        Message(role="user", text="What is my name?"),
    ]


def test_history_holds_both_sides_after_two_sends():
    """After two turns the session has 4 messages: user, assistant, user, assistant."""
    fake = FakeProvider(replies=["Hi Sam!", "Your name is Sam."])
    session = ChatSession(provider=fake)

    session.send("My name is Sam")
    session.send("What is my name?")

    assert session.history == [
        Message(role="user", text="My name is Sam"),
        Message(role="assistant", text="Hi Sam!"),
        Message(role="user", text="What is my name?"),
        Message(role="assistant", text="Your name is Sam."),
    ]


def test_new_session_starts_with_empty_history():
    """Edge case: nothing is remembered from before the program started (FR-003)."""
    session = ChatSession(provider=FakeProvider())
    assert session.history == []


# ---------- reset ----------


def test_reset_empties_the_history():
    """/reset makes the model "forget" by throwing the notebook away."""
    session = ChatSession(provider=FakeProvider())
    session.send("My name is Sam")

    session.reset()

    assert session.history == []


def test_after_reset_the_next_request_holds_only_the_new_message():
    """After a reset the earlier messages are really not sent any more."""
    fake = FakeProvider()
    session = ChatSession(provider=fake)
    session.send("My name is Sam")

    session.reset()
    session.send("What is my name?")

    assert fake.calls[1].messages == [Message(role="user", text="What is my name?")]


# ---------- system prompt ----------


def test_system_prompt_is_passed_on_every_call():
    """The short fixed instruction goes with each request, not only the first."""
    fake = FakeProvider()
    session = ChatSession(provider=fake, system_prompt="Be brief.")

    session.send("One")
    session.send("Two")

    assert [call.system_prompt for call in fake.calls] == ["Be brief.", "Be brief."]


def test_there_is_a_default_system_prompt():
    """With no system prompt given, a short default one is still sent."""
    fake = FakeProvider()
    ChatSession(provider=fake).send("Hello")
    assert fake.calls[0].system_prompt


# ---------- failures leave history unchanged (FR-012) ----------


def test_provider_error_is_passed_on_to_the_caller():
    """Failure case: the session does not hide errors; the terminal decides what to show."""
    session = ChatSession(provider=FakeProvider(error=RateLimitError(limit="per_day")))
    with pytest.raises(RateLimitError):
        session.send("Hello")


def test_provider_error_leaves_history_unchanged():
    """A failed message is not remembered, so the owner can simply try again."""
    fake = FakeProvider(replies=["Hi Sam!"])
    session = ChatSession(provider=fake)
    session.send("My name is Sam")
    fake._error = RateLimitError(limit="per_minute")  # from now on the fake pretends to fail

    with pytest.raises(RateLimitError):
        session.send("What is my name?")

    assert session.history == [
        Message(role="user", text="My name is Sam"),
        Message(role="assistant", text="Hi Sam!"),
    ]


@pytest.mark.parametrize("empty", ["", "   "])
def test_empty_reply_is_an_error_and_history_is_unchanged(empty):
    """Edge case: an empty or blank reply raises EmptyReplyError and nothing is added."""
    session = ChatSession(provider=FakeProvider(replies=[empty]))

    with pytest.raises(EmptyReplyError):
        session.send("Hello")

    assert session.history == []
