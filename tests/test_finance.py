import pytest

from india_toolkit import finance


def test_emi_reference_values():
    r = finance.emi(10_00_000, 8.5, 240)
    assert r["emi"] == 8678.23
    # The last instalment is adjusted to clear the balance, so allow a few rupees.
    assert r["total_payment"] == pytest.approx(r["emi"] * 240, abs=10)
    assert len(r["yearly"]) == 20 and r["yearly"][-1]["closing_balance"] == 0


def test_emi_zero_rate_and_partial_last_year():
    r = finance.emi(1_20_000, 0, 12)
    assert (r["emi"], r["total_interest"]) == (10_000, 0)
    assert len(finance.emi(1_00_000, 10, 18)["yearly"]) == 2


def test_emi_principal_adds_up():
    r = finance.emi(5_00_000, 9, 60)
    assert sum(y["principal_paid"] for y in r["yearly"]) == pytest.approx(5_00_000, abs=0.01)


def test_sip_reference_and_step_up():
    flat = finance.sip(10_000, 12, 10, 0)
    assert flat["invested"] == 12_00_000 and flat["future_value"] == pytest.approx(
        23_23_390.76, abs=1
    )
    assert finance.sip(10_000, 12, 10, 10)["future_value"] > flat["future_value"]
    assert finance.sip(10_000, 0, 1, 0)["gains"] == 0


def test_fd_compounding_matters():
    q = finance.fd(1_00_000, 7, 5, "quarterly")["maturity"]
    assert q == pytest.approx(1_41_477.82, abs=1)
    assert finance.fd(1_00_000, 7, 5, "yearly")["maturity"] < q
    assert finance.fd(1_00_000, 7, 0.5, "quarterly")["maturity"] > 1_00_000


def test_ppf_reference():
    r = finance.ppf(1_50_000, 15, 7.1)
    assert r["invested"] == 22_50_000 and r["maturity"] == pytest.approx(40_68_209, abs=5)
