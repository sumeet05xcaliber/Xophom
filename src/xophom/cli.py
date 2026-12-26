"""The terminal: reads what you type, runs commands or chats, and prints replies.

This is the only file that touches the terminal. Everything it uses (session, commands, provider) is
plain, testable Python. Input and output are passed in as functions, so tests can type and read for us.
"""

from collections.abc import Callable, Mapping

from xophom.chat.commands import is_command, run_command
from xophom.chat.session import ChatSession
from xophom.llm.provider import LLMProvider, build_provider
from xophom.settings import Settings, load_settings

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]

PROMPT = "you> "
REPLY_PREFIX = "xophom> "


def run_loop(session: ChatSession, input_fn: InputFn = input, output_fn: OutputFn = print) -> int:
    """Read lines until /quit, end of input or Ctrl+C. Returns the exit code (0 = fine)."""
    try:
        while True:
            line = input_fn(PROMPT).strip()
            if not line:
                continue  # empty Enter: send nothing

            if is_command(line):
                result = run_command(line, session)
                output_fn(result.output)
                if result.should_quit:
                    return 0
                continue

            reply = session.send(line)
            output_fn(REPLY_PREFIX + reply.text)
    except (EOFError, KeyboardInterrupt):
        output_fn("\nBye!")
        return 0


def main(
    environ: Mapping[str, str] | None = None,
    *,
    input_fn: InputFn = input,
    output_fn: OutputFn = print,
    make_provider: Callable[[Settings], LLMProvider] = build_provider,
) -> int:
    """Start Xophom: load settings, build the provider, show a banner, run the loop."""
    settings = load_settings(environ)
    session = ChatSession(provider=make_provider(settings))
    output_fn(f"Xophom chat · provider: {settings.provider} · model: {settings.model}")
    output_fn("Type a message, or /help for commands.")
    return run_loop(session, input_fn=input_fn, output_fn=output_fn)
