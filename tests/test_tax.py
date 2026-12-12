import pytest

from india_toolkit import tax


def total(gross, regime="new", age="below60", salaried=True, ded=0):
    return tax.calculate(gross, regime, age, salaried, ded)["total_tax"]


def test_new_regime_zero_tax_up_to_12_75_lakh_salaried():
    assert total(12_75_000) == 0
    assert total(5_00_000) == 0


def test_new_regime_known_value():
    r = tax.calculate(15_00_000, "new", "below60", True, 0)
    assert (r["taxable_income"], r["tax"], r["cess"], r["total_tax"]) == (
        14_25_000, 93_750, 3_750, 97_500,
    )  # fmt: skip


def test_new_regime_marginal_relief_just_above_12_lakh():
    # taxable 12.5L: slab tax 67,500 but tax is capped at the 50,000 earned above 12L.
    assert tax.calculate(12_50_000 + 75_000, "new", "below60", True, 0)["tax"] == 50_000


def test_not_salaried_gets_no_standard_deduction():
    assert tax.calculate(15_00_000, "new", "below60", False, 0)["taxable_income"] == 15_00_000


def test_old_regime_known_value_and_deductions():
    assert total(10_00_000, "old") == 1_06_600
    assert total(10_00_000, "old", ded=1_50_000) < total(10_00_000, "old")


def test_old_regime_rebate_up_to_5_lakh_taxable():
    assert total(5_50_000, "old") == 0  # taxable 5L after 50k standard deduction
    assert total(5_60_000, "old") > 0


@pytest.mark.parametrize(
    ("age", "expected_tax"),
    [("below60", 32_500), ("senior", 30_000), ("super_senior", 20_000)],
)
def test_old_regime_age_slabs(age, expected_tax):
    # Taxable 6L (above the 5L rebate limit), no deductions, not salaried.
    assert tax.calculate(6_00_000, "old", age, False, 0)["tax"] == expected_tax


def test_new_regime_ignores_old_deductions_and_age():
    assert total(20_00_000, "new", ded=5_00_000) == total(20_00_000, "new")
    assert total(20_00_000, "new", "super_senior") == total(20_00_000, "new")


def test_surcharge_and_marginal_relief_at_50_lakh():
    r = tax.calculate(50_10_000 + 75_000, "new", "below60", True, 0)
    # slab tax 10,83,000; uncapped 10% surcharge would be 1,08,300, relief limits it to 7,000.
    assert (r["tax"], r["surcharge"]) == (10_83_000, 7_000)
    assert tax.calculate(2_00_00_000, "new", "below60", False, 0)["surcharge"] > 0


def test_new_regime_surcharge_capped_at_25_old_goes_to_37():
    new = tax.calculate(10_00_00_000, "new", "below60", False, 0)
    old = tax.calculate(10_00_00_000, "old", "below60", False, 0)
    assert new["surcharge"] == pytest.approx(new["tax"] * 0.25)
    assert old["surcharge"] == pytest.approx(old["tax"] * 0.37)


def test_total_tax_never_decreases_with_income():
    prev = 0.0
    for gross in range(0, 3_00_00_000, 2_50_000):
        cur = total(gross)
        assert cur >= prev
        prev = cur


def test_compare_picks_cheaper():
    r = tax.calculate(30_00_000, "compare", "below60", True, 1_50_000)
    assert r["better"] == "new" and r["saving"] == 2_02_800
    heavy = tax.calculate(30_00_000, "compare", "below60", True, 10_00_000)
    assert heavy["better"] == "old"


def test_zero_income():
    assert total(0) == 0 and tax.calculate(0, "new", "below60", True, 0)["effective_rate_pct"] == 0
