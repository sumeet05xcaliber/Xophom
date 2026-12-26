"""Tests for prices and cost (data-model.md Prices, research.md R7)."""

from decimal import Decimal

import pytest

from xophom.chat.cost import Prices, estimate_cost
from xophom.llm.types import Usage


def test_prices_default_to_zero():
    prices = Prices()
    assert prices.input_per_mtok == Decimal("0")
    assert prices.output_per_mtok == Decimal("0")


def test_prices_keep_given_values():
    prices = Prices(input_per_mtok=Decimal("1"), output_per_mtok=Decimal("5"))
    assert prices.input_per_mtok == Decimal("1")
    assert prices.output_per_mtok == Decimal("5")


def test_negative_price_is_rejected():
    with pytest.raises(ValueError, match="input_per_mtok"):
        Prices(input_per_mtok=Decimal("-0.01"))


# ---------- estimate_cost (T021) ----------

ONE_AND_FIVE = Prices(input_per_mtok=Decimal("1"), output_per_mtok=Decimal("5"))


def test_cost_adds_input_and_output_at_their_own_prices():
    """Normal case: 120 in at $1/M plus 40 out at $5/M = 0.00012 + 0.0002 = $0.00032 exactly."""
    cost = estimate_cost(Usage(input_tokens=120, output_tokens=40), ONE_AND_FIVE)
    assert cost == Decimal("0.00032")


def test_cost_is_a_decimal_not_a_float():
    """Money must be exact, so the result is a Decimal (no 0.30000000000000004 surprises)."""
    cost = estimate_cost(Usage(input_tokens=1, output_tokens=1), ONE_AND_FIVE)
    assert isinstance(cost, Decimal)


def test_one_million_tokens_costs_exactly_the_price():
    """The prices are per million tokens, so a million of each costs $1 + $5."""
    cost = estimate_cost(Usage(input_tokens=1_000_000, output_tokens=1_000_000), ONE_AND_FIVE)
    assert cost == Decimal("6")


def test_free_tier_costs_nothing():
    """Default prices are 0, so any number of tokens costs 0."""
    assert estimate_cost(Usage(input_tokens=5000, output_tokens=800), Prices()) == 0


def test_zero_tokens_cost_nothing():
    """Edge case."""
    assert estimate_cost(Usage(input_tokens=0, output_tokens=0), ONE_AND_FIVE) == 0


def test_unknown_input_count_gives_unknown_cost():
    """Failure case: if a count is missing, the cost is unknown (None), never a guess."""
    assert estimate_cost(Usage(input_tokens=None, output_tokens=40), ONE_AND_FIVE) is None


def test_unknown_output_count_gives_unknown_cost():
    assert estimate_cost(Usage(input_tokens=120, output_tokens=None), ONE_AND_FIVE) is None
