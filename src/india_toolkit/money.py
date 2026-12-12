"""Decimal helpers: all money math is exact, never binary floats."""

from decimal import ROUND_HALF_UP, Decimal, localcontext

D = Decimal
_PAISE = D("0.01")


def dec(x: float | int | str) -> Decimal:
    """Convert via str so 0.1 stays 0.1."""
    return D(str(x))


def r2(x: Decimal) -> Decimal:
    return x.quantize(_PAISE, ROUND_HALF_UP)


def num(x: Decimal) -> float:
    """Rounded to paise, as a JSON number."""
    return float(r2(x))


def power(base: Decimal, exponent: Decimal) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = 40
        return base**exponent


def inr(amount: Decimal) -> str:
    """Indian digit grouping: 1234567.5 -> '₹12,34,567.50'."""
    whole, _, frac = f"{r2(abs(amount)):f}".partition(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    grouped = ",".join([*groups, tail])
    return f"{'-' if amount < 0 else ''}₹{grouped}.{frac}"
