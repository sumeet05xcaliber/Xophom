"""Tests for the fake provider's own test helpers: scripted replies, recorded calls, pretend failures."""

import pytest

from xophom.llm.errors import RateLimitError
from xophom.llm.fake import FakeProvider
from xophom.llm.types import Message, Usage


def hello():
    return [Message(role="user", text="Hello")]


def test_replies_come_back_in_order():
    """Normal case: scripted replies are used one per call, in order."""
    fake = FakeProvider(replies=["first", "second"])
    assert fake.chat(hello(), None, None).text == "first"
    assert fake.chat(hello(), None, None).text == "second"


def test_last_reply_repeats_when_script_runs_out():
    """Edge case: after the script ends, the last reply keeps coming instead of crashing."""
    fake = FakeProvider(replies=["only"])
    fake.chat(hello(), None, None)
    assert fake.chat(hello(), None, None).text == "only"


def test_empty_reply_can_be_scripted():
    """Edge case: tests for "empty reply" need a provider that returns empty text."""
    fake = FakeProvider(replies=[""])
    assert fake.chat(hello(), None, None).text == ""


def test_reply_carries_the_configured_usage_and_model():
    """The token counts and model ID are whatever the test set up."""
    fake = FakeProvider(usage=Usage(input_tokens=120, output_tokens=40), model="fake-x")
    reply = fake.chat(hello(), None, None)
    assert reply.usage == Usage(input_tokens=120, output_tokens=40)
    assert reply.model == "fake-x"


def test_every_call_is_recorded():
    """Tests can check exactly what was sent: messages, temperature and system prompt."""
    fake = FakeProvider()
    fake.chat(hello(), 0.7, "Be brief.")
    assert len(fake.calls) == 1
    call = fake.calls[0]
    assert call.messages == hello()
    assert call.temperature == 0.7
    assert call.system_prompt == "Be brief."


def test_recorded_call_is_a_copy():
    """If the caller later adds to its list, the record of the earlier call must not change."""
    fake = FakeProvider()
    history = hello()
    fake.chat(history, None, None)
    history.append(Message(role="assistant", text="Hi"))
    assert len(fake.calls[0].messages) == 1


def test_call_is_recorded_even_when_it_fails():
    """Failure case: tests can still see what was sent before the pretend error."""
    fake = FakeProvider(error=RateLimitError(limit="per_minute"))
    with pytest.raises(RateLimitError):
        fake.chat(hello(), None, None)
    assert len(fake.calls) == 1


def test_list_models_can_fail_separately():
    """/models errors are tested without making chat fail too."""
    fake = FakeProvider(list_models_error=RateLimitError())
    with pytest.raises(RateLimitError):
        fake.list_models()
    assert fake.chat(hello(), None, None).text != ""


def test_list_models_default():
    """With no set-up, the fake offers one model, its own."""
    assert FakeProvider(model="fake-x").list_models() == ["fake-x"]
