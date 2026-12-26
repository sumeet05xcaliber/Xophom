"""Reading Xophom settings from the environment and the .env file (research.md R6).

All settings are read and checked here, once, at start-up. Anything wrong stops the app with a message
that names the setting to fix. The API key is never shown when settings are printed (FR-014).
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from dotenv import load_dotenv

from xophom.chat.cost import Prices

PROVIDERS = ("gemini",)
DEFAULT_PROVIDER = "gemini"
DEFAULT_MODEL = "gemini-helium"


class SettingsError(Exception):
    """A setting is missing or invalid. The message says which one and how to fix it."""


@dataclass(frozen=True)
class Settings:
    provider: str
    api_key: str = field(repr=False)  # repr=False: never shown when settings are printed
    model: str
    prices: Prices


def load_settings(environ: Mapping[str, str] | None = None) -> Settings:
    """Read and check all settings.

    With no argument (the real app), values come from the .env file and the environment, and real
    environment variables win over .env. Tests pass their own dictionary instead, so .env is never read.
    """
    if environ is None:
        load_dotenv()
        environ = os.environ

    provider = _read(environ, "LLM_PROVIDER").lower() or DEFAULT_PROVIDER
    if provider not in PROVIDERS:
        raise SettingsError(f"LLM_PROVIDER must be one of {', '.join(PROVIDERS)}, got '{provider}'.")

    api_key = _read(environ, "GEMINI_API_KEY")
    if not api_key:
        raise SettingsError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and put your key after GEMINI_API_KEY=."
        )

    model = _read(environ, "GEMINI_CHAT_MODEL") or DEFAULT_MODEL

    prices = Prices(
        input_per_mtok=_read_price(environ, "PRICE_INPUT_PER_MTOK"),
        output_per_mtok=_read_price(environ, "PRICE_OUTPUT_PER_MTOK"),
    )
    return Settings(provider=provider, api_key=api_key, model=model, prices=prices)


def _read(environ: Mapping[str, str], name: str) -> str:
    """The value of one setting with spaces trimmed, or "" if it is not set."""
    return environ.get(name, "").strip()


def _read_price(environ: Mapping[str, str], name: str) -> Decimal:
    """A price in dollars per million tokens. Not set means 0."""
    text = _read(environ, name)
    if not text:
        return Decimal("0")
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise SettingsError(f"{name} must be a number like 0.10, got '{text}'.") from None
    if not value.is_finite():
        raise SettingsError(f"{name} must be a normal number, got '{text}'.")
    if value < 0:
        raise SettingsError(f"{name} must not be negative, got '{text}'.")
    return value
