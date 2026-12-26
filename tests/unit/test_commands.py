"""Tests for terminal commands: /help, /reset, /quit and unknown ones (contracts/cli-commands.md).

/temp and /models are added later (T032, T037).
"""

import pytest

from xophom.chat.commands import CommandResult, is_command, run_command
from xophom.chat.session import ChatSession
from xophom.llm.fake import FakeProvider


def new_session():
    return ChatSession(provider=FakeProvider())


# ---------- command or message? ----------


@pytest.mark.parametrize("line", ["/help", "/quit", "/anything"])
def test_line_starting_with_slash_is_a_command(line):
    assert is_command(line) is True


@pytest.mark.parametrize("line", ["hello", "what is 1/2?", "use /help please"])
def test_other_lines_are_chat_messages(line):
    """Edge case: a slash in the middle does not make it a command; only a leading slash does."""
    assert is_command(line) is False


# ---------- /help ----------


def test_help_lists_the_commands():
    result = run_command("/help", new_session())
    for name in ["/help", "/reset", "/quit"]:
        assert name in result.output
    assert result.should_quit is False


# ---------- /reset ----------


def test_reset_clears_the_session_history():
    session = new_session()
    session.send("My name is Sam")

    result = run_command("/reset", session)

    assert session.history == []
    assert "cleared" in result.output.lower()
    assert result.should_quit is False


# ---------- /quit ----------


def test_quit_asks_the_program_to_stop():
    result = run_command("/quit", new_session())
    assert result.should_quit is True
    assert "bye" in result.output.lower()


def test_quit_does_not_touch_the_history():
    session = new_session()
    session.send("Hello")
    run_command("/quit", session)
    assert len(session.history) == 2


# ---------- forgiving input ----------


@pytest.mark.parametrize("line", ["/QUIT", "/Quit", "/quit   "])
def test_commands_ignore_case_and_trailing_spaces(line):
    """Edge case: small typing differences still work."""
    assert run_command(line, new_session()).should_quit is True


# ---------- unknown ----------


@pytest.mark.parametrize("line", ["/foo", "/", "/hlep"])
def test_unknown_command_points_to_help(line):
    """Failure case: a mistyped command gets a hint, and the chat keeps going."""
    result = run_command(line, new_session())
    assert "unknown command" in result.output.lower()
    assert "/help" in result.output
    assert result.should_quit is False


def test_result_has_output_and_quit_flag():
    """CommandResult is a small value: the text to print and whether to stop."""
    result = CommandResult(output="Bye!", should_quit=True)
    assert result.output == "Bye!"
    assert result.should_quit is True
    assert CommandResult(output="Hi").should_quit is False
