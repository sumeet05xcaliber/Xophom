"""Prices and cost of a reply (data-model.md Prices, research.md R7)."""

from dataclasses import dataclass
from decimal import Decimal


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
