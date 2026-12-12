"""Amounts in Indian words and Indian digit grouping."""

from decimal import Decimal
from typing import Any

from india_toolkit.money import D, dec, inr, r2

_ONES = [
    "Zero",
    "One",
    "Two",
    "Three",
    "Four",
    "Five",
    "Six",
    "Seven",
    "Eight",
    "Nine",
    "Ten",
    "Eleven",
    "Twelve",
    "Thirteen",
    "Fourteen",
    "Fifteen",
    "Sixteen",
    "Seventeen",
    "Eighteen",
    "Nineteen",
]
_TENS = ["_", "_", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]
MAX_AMOUNT = D(10) ** 13  # 10 lakh crore


def _below_1000(n: int) -> str:
    parts = []
    if n >= 100:
        parts.append(f"{_ONES[n // 100]} Hundred")
        n %= 100
    if n >= 20:
        parts.append(_TENS[n // 10] + (f"-{_ONES[n % 10]}" if n % 10 else ""))
    elif n:
        parts.append(_ONES[n])
    return " ".join(parts)


def _words(n: int) -> str:
    """Indian system: thousand, lakh, crore (crore repeats for larger numbers)."""
    if n == 0:
        return "Zero"
    parts = []
    for size, name in ((10**7, "Crore"), (10**5, "Lakh"), (10**3, "Thousand")):
        count, n = divmod(n, size)
        if count:
            parts.append(f"{_words(count) if name == 'Crore' else _below_1000(count)} {name}")
    if n:
        parts.append(_below_1000(n))
    return " ".join(parts)


def convert(amount: float) -> dict[str, Any]:
    value: Decimal = r2(dec(amount))
    if value < 0 or value >= MAX_AMOUNT:
        raise ValueError("amount must be between 0 and 10 lakh crore.")
    rupees, paise = int(value), int((value - int(value)) * 100)
    text = f"{_words(rupees)} Rupees" + (f" and {_words(paise)} Paise" if paise else "")
    return {"words": f"{text} Only", "formatted": inr(value)}
