"""Loan EMI and investment growth (SIP, FD, PPF)."""

from typing import Any, Literal

from india_toolkit.money import D, dec, num, power, r2

Compounding = Literal["monthly", "quarterly", "half_yearly", "yearly"]
_PER_YEAR: dict[str, int] = {"monthly": 12, "quarterly": 4, "half_yearly": 2, "yearly": 1}
PPF_MAX_DEPOSIT = 1_50_000
PPF_MIN_DEPOSIT = 500


def emi(principal: float, annual_rate_pct: float, months: int) -> dict[str, Any]:
    p, r = dec(principal), dec(annual_rate_pct) / 1200
    pay = (
        r2(p / months)
        if r == 0
        else r2(p * r * power(1 + r, D(months)) / (power(1 + r, D(months)) - 1))
    )
    balance, years = p, []
    paid_p = paid_i = D(0)
    for m in range(1, months + 1):
        interest = r2(balance * r)
        principal_part = balance if m == months else pay - interest
        balance -= principal_part
        paid_p, paid_i = paid_p + principal_part, paid_i + interest
        if m % 12 == 0 or m == months:
            years.append(
                {
                    "year": (m + 11) // 12,
                    "principal_paid": num(paid_p),
                    "interest_paid": num(paid_i),
                    "closing_balance": num(balance),
                }
            )
            paid_p = paid_i = D(0)
    total_interest = sum((D(str(y["interest_paid"])) for y in years), D(0))
    return {
        "emi": num(pay),
        "total_interest": num(total_interest),
        "total_payment": num(p + total_interest),
        "yearly": years,
    }


def sip(monthly: float, annual_return_pct: float, years: int, step_up_pct: float) -> dict[str, Any]:
    """Nominal monthly rate (annual/12); each instalment is invested at the start of the month."""
    rate, amount = dec(annual_return_pct) / 1200, dec(monthly)
    value = invested = D(0)
    for month in range(years * 12):
        if month and month % 12 == 0:
            amount *= 1 + dec(step_up_pct) / 100
        amount = r2(amount)
        invested += amount
        value = (value + amount) * (1 + rate)
    return {
        "invested": num(invested),
        "future_value": num(value),
        "gains": num(value - invested),
        "assumptions": "nominal monthly compounding (annual rate/12), invested at month start; "
        "returns are not guaranteed",
    }


def fd(principal: float, annual_rate_pct: float, years: float, compounding: Compounding) -> dict:
    n = _PER_YEAR[compounding]
    p = dec(principal)
    maturity = p * power(1 + dec(annual_rate_pct) / (100 * n), dec(years) * n)
    return {
        "maturity": num(maturity),
        "interest": num(maturity - p),
        "compounding": compounding,
    }


def ppf(yearly_deposit: float, years: int, annual_rate_pct: float) -> dict[str, Any]:
    """Deposit made before the 5th of April each year, interest credited yearly."""
    deposit, rate = dec(yearly_deposit), dec(annual_rate_pct) / 100
    balance = D(0)
    for _ in range(years):
        balance = r2((balance + deposit) * (1 + rate))
    invested = deposit * years
    return {
        "invested": num(invested),
        "maturity": num(balance),
        "interest": num(balance - invested),
        "assumptions": "full yearly deposit made before the 5th of April; the PPF rate is set by "
        "the government every quarter, so check the current rate",
    }
