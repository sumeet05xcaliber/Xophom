"""Tests for the basic data shapes: Message, Usage and Reply (data-model.md)."""

import dataclasses

import pytest

from xophom.llm.types import Message, Reply, Usage


# ---------- Message ----------


def test_message_keeps_role_and_text():
    """A normal user message stores what it was given."""
    msg = Message(role="user", text="Hello")
    assert msg.role == "user"
    assert msg.text == "Hello"


def test_message_accepts_assistant_role():
    """The model's replies use the role "assistant"."""
    msg = Message(role="assistant", text="Hi there")
    assert msg.role == "assistant"


def test_message_rejects_unknown_role():
    """Only "user" and "assistant" are allowed (failure case)."""
    with pytest.raises(ValueError, match="role"):
        Message(role="robot", text="Hello")


def test_message_rejects_empty_text():
    """A message with no text makes no sense (edge case)."""
    with pytest.raises(ValueError, match="text"):
        Message(role="user", text="")


def test_message_rejects_whitespace_only_text():
    """Spaces only count as empty too (edge case)."""
    with pytest.raises(ValueError, match="text"):
        Message(role="user", text="   ")


def test_message_cannot_be_changed_after_creation():
    """Messages are frozen, so history can't be edited by accident."""
    msg = Message(role="user", text="Hello")
    with pytest.raises(dataclasses.FrozenInstanceError):
        msg.text = "Changed"


def test_two_messages_with_same_values_are_equal():
    """Tests compare messages by value, so equal content must mean equal objects."""
    assert Message(role="user", text="Hi") == Message(role="user", text="Hi")


# ---------- Usage ----------


def test_usage_counts_default_to_unknown():
    """If the provider reports nothing, both counts are None (unknown)."""
    usage = Usage()
    assert usage.input_tokens is None
    assert usage.output_tokens is None


def test_usage_keeps_counts():
    """Normal case: the counts are stored as given."""
    usage = Usage(input_tokens=120, output_tokens=40)
    assert usage.input_tokens == 120
    assert usage.output_tokens == 40


def test_usage_allows_zero():
    """Zero tokens is a valid count (edge case)."""
    usage = Usage(input_tokens=0, output_tokens=0)
    assert usage.input_tokens == 0


def test_usage_rejects_negative_input_tokens():
    """A negative count is impossible, so it is an error (failure case)."""
    with pytest.raises(ValueError, match="input_tokens"):
        Usage(input_tokens=-1, output_tokens=5)


def test_usage_rejects_negative_output_tokens():
    """Same rule for output tokens (failure case)."""
    with pytest.raises(ValueError, match="output_tokens"):
        Usage(input_tokens=5, output_tokens=-1)


# ---------- Reply ----------


def test_reply_keeps_text_usage_and_model():
    """A reply bundles the text, its token usage and which model answered."""
    usage = Usage(input_tokens=10, output_tokens=3)
    reply = Reply(text="Paris", usage=usage, model="gemini-helium")
    assert reply.text == "Paris"
    assert reply.usage == usage
    assert reply.model == "gemini-helium"


def test_reply_allows_empty_text():
    """Reply may be empty; the chat session decides that is an error, not Reply (edge case)."""
    reply = Reply(text="", usage=Usage(), model="gemini-helium")
    assert reply.text == ""
