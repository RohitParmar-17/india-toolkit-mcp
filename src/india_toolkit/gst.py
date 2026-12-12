"""GST add / remove with CGST+SGST (same state) or IGST (inter-state) split."""

from typing import Any

from india_toolkit.money import dec, num, r2


def calculate(amount: float, rate_pct: float, inclusive: bool, intra_state: bool) -> dict[str, Any]:
    amt, rate = r2(dec(amount)), dec(rate_pct)
    base = r2(amt * 100 / (100 + rate)) if inclusive else amt
    gst = amt - base if inclusive else r2(base * rate / 100)
    out: dict[str, Any] = {
        "base": num(base),
        "gst_rate_pct": float(rate),
    }
    if intra_state:
        cgst = r2(gst / 2)
        out |= {"cgst": num(cgst), "sgst": num(gst - cgst)}
    else:
        out["igst"] = num(gst)
    return out | {"gst_total": num(gst), "total": num(base + gst)}
