"""FastMCP app and tools. Thin: validate, call a pure function, return compact output."""

import functools
import logging
import os
from collections.abc import Callable
from typing import Annotated, Any, Literal

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from india_toolkit import finance, gst, ids, tax, words

log = logging.getLogger(__name__)
HTTP = os.environ.get("MCP_TRANSPORT") == "http"

# Public, stateless, no auth, no user data: safe to expose over streamable HTTP.
mcp = FastMCP(
    "india-toolkit",
    instructions=(
        "Exact India utilities: GST, income tax (old vs new regime), EMI, SIP/FD/PPF, "
        "amount in words, and PAN/GSTIN/IFSC/PIN format validation. Results are calculations, "
        "not tax or legal advice. Prefer these tools over mental arithmetic."
    ),
    host="0.0.0.0" if HTTP else "127.0.0.1",
    port=int(os.environ.get("PORT", "8000")),
    stateless_http=HTTP,
    json_response=HTTP,
)

_READ_ONLY = ToolAnnotations(readOnlyHint=True, idempotentHint=True, openWorldHint=False)
Money = Annotated[float, Field(ge=0, le=1e13, description="Amount in rupees")]
Pct = Annotated[float, Field(ge=0, le=100)]


def tool(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Register a read-only tool; domain errors become clean messages, never stack traces."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except ValueError as e:
            raise ToolError(str(e)) from None
        except Exception as e:
            log.exception("tool %s failed", fn.__name__)
            raise ToolError(f"Internal error ({type(e).__name__}).") from None

    return mcp.tool(annotations=_READ_ONLY)(wrapper)


@tool
def gst_calculate(
    amount: Money,
    rate_pct: Pct,
    amount_includes_gst: bool = False,
    same_state: bool = True,
) -> dict[str, Any]:
    """Add GST to a price, or extract it from a GST-inclusive price.

    `rate_pct` is the GST rate (current slabs: 0, 5, 18, 40; a few items such as gold have
    special rates). `same_state=True` splits into CGST + SGST; False gives IGST.
    """
    return gst.calculate(amount, rate_pct, amount_includes_gst, same_state)


@tool
def income_tax(
    annual_income: Money,
    regime: Literal["new", "old", "compare"] = "compare",
    age: Literal["below60", "senior", "super_senior"] = "below60",
    salaried: bool = True,
    old_regime_deductions: Annotated[float, Field(ge=0, le=1e13)] = 0,
) -> dict[str, Any]:
    """Income tax for a resident individual (salary / ordinary income), FY 2025-26 and 2026-27.

    `regime='compare'` returns both regimes and which is cheaper. `salaried=True` applies the
    standard deduction (75,000 new / 50,000 old). `old_regime_deductions` is the total you claim
    under the old regime (80C, 80D, HRA, home-loan interest...); limits are not checked. `age`
    only matters for the old regime. Includes rebate, surcharge with marginal relief, and 4%
    cess. Excludes capital gains. An estimate, not tax advice.
    """
    return tax.calculate(annual_income, regime, age, salaried, old_regime_deductions)


@tool
def emi_calculate(
    loan_amount: Annotated[float, Field(gt=0, le=1e11)],
    annual_rate_pct: Annotated[float, Field(ge=0, le=100)],
    tenure_months: Annotated[int, Field(ge=1, le=480)],
) -> dict[str, Any]:
    """Loan EMI, total interest and a year-by-year principal/interest/balance summary."""
    return finance.emi(loan_amount, annual_rate_pct, tenure_months)


@tool
def sip_calculate(
    monthly_amount: Annotated[float, Field(gt=0, le=1e9)],
    expected_annual_return_pct: Annotated[float, Field(ge=0, le=50)],
    years: Annotated[int, Field(ge=1, le=50)],
    yearly_step_up_pct: Annotated[float, Field(ge=0, le=100)] = 0,
) -> dict[str, Any]:
    """Future value of a monthly SIP, optionally increasing the instalment every year."""
    return finance.sip(monthly_amount, expected_annual_return_pct, years, yearly_step_up_pct)


@tool
def fd_calculate(
    principal: Annotated[float, Field(gt=0, le=1e11)],
    annual_rate_pct: Annotated[float, Field(ge=0, le=50)],
    years: Annotated[float, Field(gt=0, le=50)],
    compounding: Literal["monthly", "quarterly", "half_yearly", "yearly"] = "quarterly",
) -> dict[str, Any]:
    """Fixed deposit maturity amount (Indian banks usually compound quarterly)."""
    return finance.fd(principal, annual_rate_pct, years, compounding)


@tool
def ppf_calculate(
    yearly_deposit: Annotated[float, Field(ge=finance.PPF_MIN_DEPOSIT, le=finance.PPF_MAX_DEPOSIT)],
    annual_rate_pct: Pct = 7.1,
    years: Annotated[int, Field(ge=1, le=50)] = 15,
) -> dict[str, Any]:
    """PPF maturity. Deposit is 500 to 1,50,000 a year. The rate is set quarterly by the
    government (default 7.1%); pass the current rate for an accurate result.
    """
    return finance.ppf(yearly_deposit, years, annual_rate_pct)


@tool
def amount_in_words(amount: Money) -> dict[str, Any]:
    """Write an amount in Indian words (lakh/crore) as used on cheques, plus ₹1,23,456.00
    style grouping.
    """
    return words.convert(amount)


@tool
def validate_id(kind: Literal["pan", "gstin", "ifsc", "pincode"], value: str) -> dict[str, Any]:
    """Check the format of a PAN, GSTIN (including checksum), IFSC or PIN code, offline.

    Decodes what the format reveals (PAN holder type, GSTIN state, PIN region). It cannot
    confirm the number was actually issued.
    """
    return ids.validate(kind, value[:64])
