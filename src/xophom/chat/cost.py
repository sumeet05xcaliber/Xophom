"""Prices and cost of a reply (data-model.md Prices, research.md R7)."""

from dataclasses import dataclass
from decimal import Decimal

from xophom.llm.types import Usage

ONE_MILLION = Decimal(1_000_000)


@dataclass(frozen=True)
class Prices:
    """US dollars per million tokens. Zero means free (the free tier)."""

    input_per_mtok: Decimal = Decimal("0")
    output_per_mtok: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        if self.input_per_mtok < 0:
            raise ValueError("input_per_mtok must not be negative")
        if self.output_per_mtok < 0:
            raise ValueError("output_per_mtok must not be negative")


def estimate_cost(usage: Usage, prices: Prices) -> Decimal | None:

    if usage.input_tokens is None or usage.output_tokens is None:
        return None

    input_cost = usage.input_tokens * prices.input_per_mtok / ONE_MILLION
    output_cost = usage.output_tokens * prices.output_per_mtok / ONE_MILLION

    return input_cost + output_cost
