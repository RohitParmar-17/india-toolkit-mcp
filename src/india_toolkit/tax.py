"""Income tax for a resident individual on salary / ordinary income.

RULES (FY 2025-26 and FY 2026-27, per published slabs; verify against the Income Tax
Department before relying on them): update the tables below when the Budget changes them.
Not covered: capital gains, non-residents, HUF/firms, AMT, rounding to the nearest Rs 10.
"""

from typing import Any, Literal

from india_toolkit.money import D, dec, num

Regime = Literal["new", "old"]
Age = Literal["below60", "senior", "super_senior"]
Slabs = list[tuple[int | None, int]]  # (upper bound, rate %); None = no upper bound

NEW_SLABS: Slabs = [
    (4_00_000, 0), (8_00_000, 5), (12_00_000, 10), (16_00_000, 15),
    (20_00_000, 20), (24_00_000, 25), (None, 30),
]  # fmt: skip
OLD_SLABS: dict[str, Slabs] = {
    "below60": [(2_50_000, 0), (5_00_000, 5), (10_00_000, 20), (None, 30)],
    "senior": [(3_00_000, 0), (5_00_000, 5), (10_00_000, 20), (None, 30)],
    "super_senior": [(5_00_000, 0), (10_00_000, 20), (None, 30)],
}
STANDARD_DEDUCTION = {"new": 75_000, "old": 50_000}
NEW_REBATE_LIMIT = 12_00_000  # no tax up to this taxable income (new regime)
OLD_REBATE_LIMIT, OLD_REBATE_MAX = 5_00_000, 12_500
# (income above, surcharge %); the new regime caps surcharge at 25%.
SURCHARGE = [(50_00_000, 10), (1_00_00_000, 15), (2_00_00_000, 25), (5_00_00_000, 37)]
CESS_PCT = D(4)
RULES = "FY 2025-26 / 2026-27, resident individual, salary or ordinary income"


def slab_tax(taxable: D, slabs: Slabs) -> D:
    tax, lower = D(0), D(0)
    for upper, rate in slabs:
        top = taxable if upper is None else min(taxable, D(upper))
        if top > lower:
            tax += (top - lower) * rate / 100
        if upper is None or taxable <= upper:
            break
        lower = D(upper)
    return tax


def _after_rebate(taxable: D, regime: Regime, slabs: Slabs) -> D:
    """Tax after section 87A rebate (new regime includes marginal relief just above 12L)."""
    base = slab_tax(taxable, slabs)
    if regime == "new":
        return min(base, max(D(0), taxable - NEW_REBATE_LIMIT))
    if taxable <= OLD_REBATE_LIMIT:
        return base - min(base, D(OLD_REBATE_MAX))
    return base


def _surcharge(tax: D, taxable: D, regime: Regime, slabs: Slabs) -> D:
    levels = SURCHARGE if regime == "old" else SURCHARGE[:3]
    idx = max((i for i, (t, _) in enumerate(levels) if taxable > t), default=-1)
    if idx < 0:
        return D(0)
    threshold, rate = levels[idx]
    prev_rate = levels[idx - 1][1] if idx else 0
    # Marginal relief: tax + surcharge may not exceed what was payable at the threshold
    # plus the income earned above it.
    at_threshold = _after_rebate(D(threshold), regime, slabs) * (1 + D(prev_rate) / 100)
    capped = min(tax * (1 + D(rate) / 100), at_threshold + (taxable - threshold))
    return max(D(0), capped - tax)


def _one(gross: D, regime: Regime, age: Age, salaried: bool, deductions: D) -> dict[str, Any]:
    std = min(D(STANDARD_DEDUCTION[regime]), gross) if salaried else D(0)
    taxable = max(D(0), gross - std - (deductions if regime == "old" else D(0)))
    slabs = NEW_SLABS if regime == "new" else OLD_SLABS[age]
    tax = _after_rebate(taxable, regime, slabs)
    surcharge = _surcharge(tax, taxable, regime, slabs)
    cess = (tax + surcharge) * CESS_PCT / 100
    total = tax + surcharge + cess
    return {
        "regime": regime,
        "taxable_income": num(taxable),
        "tax": num(tax),
        "surcharge": num(surcharge),
        "cess": num(cess),
        "total_tax": num(total),
        "effective_rate_pct": num(total * 100 / gross) if gross else 0.0,
    }


def calculate(
    gross_income: float,
    regime: Regime | Literal["compare"],
    age: Age,
    salaried: bool,
    old_regime_deductions: float,
) -> dict[str, Any]:
    gross, deductions = dec(gross_income), dec(old_regime_deductions)
    if regime != "compare":
        return _one(gross, regime, age, salaried, deductions) | {"rules": RULES}
    new = _one(gross, "new", age, salaried, deductions)
    old = _one(gross, "old", age, salaried, deductions)
    gap = round(old["total_tax"] - new["total_tax"], 2)
    return {
        "new": new,
        "old": old,
        "better": "new" if gap > 0 else "old" if gap < 0 else "same",
        "saving": abs(gap),
        "rules": RULES,
    }
