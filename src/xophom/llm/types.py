"""The basic data shapes used when talking to an LLM: Message, Usage and Reply."""
from dataclasses import dataclass

ROLES = ("user" , "assistant")


@dataclass(frozen=True)
class Message:
    role: str
    text: str

    def __post_init__(self) -> None:
        if self.role not in ROLES:
            raise ValueError(f"role must be 'user' or 'assistant' , got {self.role!r}")
        if not self.text.strip():
            raise ValueError("text must not be empty")




@dataclass(frozen=True)
class Usage:
    input_tokens : int | None = None
    output_tokens : int | None = None
    def __post_init__(self) -> None:
        if self.input_tokens is not None and self.input_tokens < 0:
                raise ValueError("input_tokens must not be negative")
        if self.output_tokens is not None and self.output_tokens < 0:
            raise ValueError("output_tokens must not be negative")



@dataclass(frozen=True)
class Reply:
     text: str
     usage: Usage
     model: str
