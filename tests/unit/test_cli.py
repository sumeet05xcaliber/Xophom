"""Tests for the terminal loop and start-up (contracts/cli-commands.md).

The loop gets its input and output as functions, so tests feed it a script of typed lines and collect
everything it prints. No real terminal, no network. Token lines (T022) and error messages (T027) come later.
"""

from xophom.chat.session import ChatSession
from xophom.cli import main, run_loop
from xophom.llm.fake import FakeProvider


class Terminal:
    """Plays the person at the keyboard: types scripted lines and remembers everything printed."""

    def __init__(self, *lines, then=EOFError):
        self.lines = list(lines)
        self.then = then  # what happens after the script runs out (like closing the window)
        self.prompts = []
        self.printed = []

    def input(self, prompt=""):
        self.prompts.append(prompt)
        if not self.lines:
            raise self.then()
        line = self.lines.pop(0)
        if isinstance(line, type) and issubclass(line, BaseException):
            raise line()
        return line

    def print(self, text=""):
        self.printed.append(str(text))

    @property
    def screen(self):
        return "\n".join(self.printed)


def run(terminal, fake=None):
    fake = fake or FakeProvider(replies=["Hi Sam!", "Your name is Sam."])
    session = ChatSession(provider=fake)
    code = run_loop(session, input_fn=terminal.input, output_fn=terminal.print)
    return code, fake, session


# ---------- chatting ----------


def test_message_gets_a_reply_printed():
    """Normal case: type a message, see the model's reply."""
    terminal = Terminal("My name is Sam")
    run(terminal)
    assert "xophom> Hi Sam!" in terminal.printed


def test_prompt_shows_you():
    terminal = Terminal("Hello")
    run(terminal)
    assert terminal.prompts[0] == "you> "


def test_history_carries_over_between_lines():
    """The loop keeps one session, so the second request includes the first exchange."""
    terminal = Terminal("My name is Sam", "What is my name?")
    _, fake, _ = run(terminal)
    assert len(fake.calls[1].messages) == 3
    assert "xophom> Your name is Sam." in terminal.printed


def test_spaces_around_a_message_are_removed():
    terminal = Terminal("   hello   ")
    _, fake, _ = run(terminal)
    assert fake.calls[0].messages[-1].text == "hello"


def test_empty_and_blank_lines_send_nothing():
    """Edge case: pressing Enter on nothing does not spend a request."""
    terminal = Terminal("", "   ")
    _, fake, _ = run(terminal)
    assert fake.calls == []


# ---------- commands ----------


def test_command_output_is_printed_and_nothing_is_sent():
    terminal = Terminal("/help")
    _, fake, _ = run(terminal)
    assert "/reset" in terminal.screen
    assert fake.calls == []


def test_reset_command_clears_history_inside_the_loop():
    terminal = Terminal("My name is Sam", "/reset", "What is my name?")
    _, fake, _ = run(terminal)
    assert len(fake.calls[1].messages) == 1


def test_quit_stops_the_loop_with_exit_code_0():
    """/quit ends the program cleanly; lines after it are never read."""
    terminal = Terminal("/quit", "this is never read")
    code, fake, _ = run(terminal)
    assert code == 0
    assert "Bye!" in terminal.printed
    assert terminal.lines == ["this is never read"]
    assert fake.calls == []


# ---------- leaving without /quit ----------


def test_end_of_input_ends_cleanly():
    """Edge case: Ctrl+Z / closed input behaves like /quit."""
    terminal = Terminal("Hello", then=EOFError)
    code, _, _ = run(terminal)
    assert code == 0
    assert any("Bye" in text for text in terminal.printed)


def test_ctrl_c_while_typing_ends_cleanly():
    terminal = Terminal(KeyboardInterrupt)
    code, _, _ = run(terminal)
    assert code == 0
    assert any("Bye" in text for text in terminal.printed)


def test_ctrl_c_while_waiting_for_the_model_ends_cleanly():
    """Edge case: Ctrl+C during a slow reply exits without a stack trace."""
    terminal = Terminal("Hello")
    code, _, _ = run(terminal, fake=FakeProvider(error=KeyboardInterrupt()))
    assert code == 0


# ---------- start-up ----------


def test_main_prints_a_banner_with_provider_and_model_then_runs():
    """main() reads settings, builds the provider, shows what it is using, and starts the loop."""
    terminal = Terminal("/quit")
    built_with = []

    def make_provider(settings):
        built_with.append(settings)
        return FakeProvider()

    code = main(
        environ={"GEMINI_API_KEY": "test-key-not-real", "GEMINI_CHAT_MODEL": "gemini-4-hydrogen"},
        input_fn=terminal.input,
        output_fn=terminal.print,
        make_provider=make_provider,
    )

    assert code == 0
    assert built_with[0].model == "gemini-4-hydrogen"
    assert "gemini" in terminal.printed[0]
    assert "gemini-4-hydrogen" in terminal.printed[0]
    assert "/help" in terminal.screen
    assert "test-key-not-real" not in terminal.screen
