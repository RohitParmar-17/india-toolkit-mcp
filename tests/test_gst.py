from india_toolkit import gst


def test_add_gst_intra_state():
    assert gst.calculate(1000, 18, False, True) == {
        "base": 1000.0, "gst_rate_pct": 18.0, "cgst": 90.0, "sgst": 90.0,
        "gst_total": 180.0, "total": 1180.0,
    }  # fmt: skip


def test_extract_gst_inter_state():
    r = gst.calculate(1180, 18, True, False)
    assert (r["base"], r["igst"], r["total"]) == (1000.0, 180.0, 1180.0)


def test_odd_paise_split_sums_exactly():
    r = gst.calculate(0.5, 5, False, True)  # gst = 0.03 -> 0.02 + 0.01
    assert r["cgst"] + r["sgst"] == r["gst_total"]


def test_zero_rate_and_roundtrip():
    assert gst.calculate(250, 0, False, True)["gst_total"] == 0
    added = gst.calculate(999.99, 5, False, False)["total"]
    assert gst.calculate(added, 5, True, False)["base"] == 999.99
