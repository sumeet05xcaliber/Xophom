"""Terminal commands: lines that start with "/" (contracts/cli-commands.md)."""

from dataclasses import dataclass

from xophom.chat.session import ChatSession

HELP_TEXT = """Commands:
  /help    show this list
  /reset   forget the conversation
  /temp    show or set the temperature, e.g. /temp 0.7
  /models  list the model IDs your key can use
  /quit    exit"""


@dataclass(frozen=True)
class CommandResult:
    """What a command wants the terminal to do: print some text, and maybe stop."""

    output: str
    should_quit: bool = False


def is_command(line: str) -> bool:
    """A line is a command if it starts with "/"."""
    return line.startswith("/")


def run_command(line: str, session: ChatSession) -> CommandResult:
    """Run one command and say what to print."""
    name = line.split()[0].lower() if line.split() else "/"

    if name == "/help":
        return CommandResult(HELP_TEXT)

    if name == "/reset":
        session.reset()
        return CommandResult("History cleared. I've forgotten our conversation.")

    if name == "/quit":
        return CommandResult("Bye!", should_quit=True)

    return CommandResult(f"Unknown command {name}. Type /help to see the commands.")
