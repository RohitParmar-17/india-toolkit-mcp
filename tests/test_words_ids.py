import pytest

from india_toolkit import ids, words
from india_toolkit.money import D, inr


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        (0, "Zero Rupees Only"),
        (1, "One Rupees Only"),
        (100000, "One Lakh Rupees Only"),
        (
            123456.5,
            "One Lakh Twenty-Three Thousand Four Hundred Fifty-Six Rupees and Fifty Paise Only",
        ),
        (15_00_00_000, "Fifteen Crore Rupees Only"),
        (150_00_00_000, "One Hundred Fifty Crore Rupees Only"),
        (0.05, "Zero Rupees and Five Paise Only"),
        (10_000_000.01, "One Crore Rupees and One Paise Only"),
    ],
)
def test_words(amount, expected):
    assert words.convert(amount)["words"] == expected


def test_words_limits():
    for bad in (-1, 1e14):
        with pytest.raises(ValueError):
            words.convert(bad)


def test_indian_grouping():
    assert inr(D("1234567.5")) == "₹12,34,567.50"
    assert inr(D("999")) == "₹999.00"
    assert inr(D("1000")) == "₹1,000.00"
    assert inr(D("-100000")) == "-₹1,00,000.00"


def test_pan():
    ok = ids.validate("pan", " abcpe1234f ")
    assert ok["valid"] and ok["normalized"] == "ABCPE1234F" and ok["holder_type"] == "Individual"
    assert not ids.validate("pan", "ABCPE12345")["valid"]
    assert "holder type" in ids.validate("pan", "ABCXE1234F")["reason"]


def test_gstin():
    ok = ids.validate("gstin", "27AAPFU0939F1ZV")
    assert ok["valid"] and ok["state"] == "Maharashtra" and ok["pan"] == "AAPFU0939F"
    bad = ids.validate("gstin", "27AAPFU0939F1ZX")
    assert not bad["valid"] and "Checksum" in bad["reason"]
    assert "state code" in ids.validate("gstin", "00AAPFU0939F1ZV")["reason"]
    assert not ids.validate("gstin", "short")["valid"]


def test_ifsc_and_pincode():
    ok = ids.validate("ifsc", "sbin0001234")
    assert ok["valid"] and ok["bank_code"] == "SBIN"
    assert not ids.validate("ifsc", "SBIN1001234")["valid"]
    assert ids.validate("pincode", "560001")["region"].startswith("Andhra")
    assert not ids.validate("pincode", "060001")["valid"]
    assert not ids.validate("pincode", "56001")["valid"]
