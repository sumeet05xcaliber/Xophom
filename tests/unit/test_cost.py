"""Tests for prices and cost (data-model.md Prices; estimate_cost tests are added in T021)."""

from decimal import Decimal

import pytest

from xophom.chat.cost import Prices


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
