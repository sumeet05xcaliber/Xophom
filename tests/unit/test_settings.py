"""Tests for reading settings (research.md R6, data-model.md Settings and Prices).

Every test passes its own small dictionary of settings, so the real .env file and the real API key are
never read.
"""

from decimal import Decimal

import pytest

from xophom.settings import SettingsError, load_settings

FAKE_KEY = "test-key-not-real-123"


def env(**overrides):
    """A complete, valid set of settings, with any value replaced by the test."""
    values = {"GEMINI_API_KEY": FAKE_KEY}
    values.update(overrides)
    return values


# ---------- normal case ----------


def test_reads_all_values():
    """Normal case: every setting given is read."""
    settings = load_settings(
        env(
            LLM_PROVIDER="gemini",
            GEMINI_CHAT_MODEL="gemini-4-hydrogen",
            PRICE_INPUT_PER_MTOK="0.10",
            PRICE_OUTPUT_PER_MTOK="0.40",
        )
    )
    assert settings.provider == "gemini"
    assert settings.api_key == FAKE_KEY
    assert settings.model == "gemini-4-hydrogen"
    assert settings.prices.input_per_mtok == Decimal("0.10")
    assert settings.prices.output_per_mtok == Decimal("0.40")


def test_spaces_around_values_are_ignored():
    """Edge case: stray spaces from copy-pasting into .env do not break anything."""
    settings = load_settings(env(GEMINI_API_KEY=f"  {FAKE_KEY}  ", GEMINI_CHAT_MODEL=" gemini-helium "))
    assert settings.api_key == FAKE_KEY
    assert settings.model == "gemini-helium"


# ---------- defaults ----------


def test_model_defaults_to_gemini_helium():
    """With no model set, use the free-tier model chosen in DECISIONS.md D2."""
    assert load_settings(env()).model == "gemini-helium"


def test_blank_model_also_uses_the_default():
    """Edge case: GEMINI_CHAT_MODEL= with nothing after it counts as not set."""
    assert load_settings(env(GEMINI_CHAT_MODEL="")).model == "gemini-helium"


def test_provider_defaults_to_gemini():
    assert load_settings(env()).provider == "gemini"


def test_provider_name_is_not_case_sensitive():
    assert load_settings(env(LLM_PROVIDER="Gemini")).provider == "gemini"


def test_prices_default_to_zero():
    """Free tier: no prices set means every reply costs 0."""
    prices = load_settings(env()).prices
    assert prices.input_per_mtok == Decimal("0")
    assert prices.output_per_mtok == Decimal("0")


# ---------- failure cases ----------


def test_missing_key_is_an_error_naming_the_setting():
    """Failure case: no key means the app cannot work, and the message says what to fill in."""
    with pytest.raises(SettingsError, match="GEMINI_API_KEY"):
        load_settings({})


def test_blank_key_is_an_error():
    """Edge case: GEMINI_API_KEY= followed by spaces is still missing."""
    with pytest.raises(SettingsError, match="GEMINI_API_KEY"):
        load_settings(env(GEMINI_API_KEY="   "))


def test_unknown_provider_is_an_error():
    with pytest.raises(SettingsError, match="LLM_PROVIDER"):
        load_settings(env(LLM_PROVIDER="openai"))


@pytest.mark.parametrize("bad", ["abc", "1,5", "NaN", "Infinity"])
def test_price_that_is_not_a_number_is_an_error(bad):
    """Failure case: the message names the setting so the owner can find it in .env."""
    with pytest.raises(SettingsError, match="PRICE_INPUT_PER_MTOK"):
        load_settings(env(PRICE_INPUT_PER_MTOK=bad))


def test_negative_price_is_an_error():
    with pytest.raises(SettingsError, match="PRICE_OUTPUT_PER_MTOK"):
        load_settings(env(PRICE_OUTPUT_PER_MTOK="-1"))


# ---------- privacy (FR-014) ----------


def test_key_is_hidden_when_settings_are_printed():
    """Printing or logging the settings object must never show the API key."""
    settings = load_settings(env())
    assert FAKE_KEY not in repr(settings)
    assert FAKE_KEY not in str(settings)
