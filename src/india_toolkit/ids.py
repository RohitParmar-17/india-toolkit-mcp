"""Offline format and checksum validation for Indian identifiers.

Validation proves the *format* (and the checksum, for GSTIN), not that the number is issued
or belongs to anyone. Aadhaar is deliberately unsupported (sensitive personal data).
"""

import re
from collections.abc import Callable
from typing import Any, Literal

IdKind = Literal["pan", "gstin", "ifsc", "pincode"]

_PAN = re.compile(r"[A-Z]{5}[0-9]{4}[A-Z]")
_GSTIN = re.compile(r"(\d{2})([A-Z]{5}\d{4}[A-Z])([1-9A-Z])Z([0-9A-Z])")
_IFSC = re.compile(r"([A-Z]{4})0([A-Z0-9]{6})")
_PIN = re.compile(r"[1-9]\d{5}")
_B36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

PAN_HOLDER = {
    "P": "Individual", "C": "Company", "H": "HUF", "F": "Firm / LLP", "A": "Association of Persons",
    "T": "Trust", "B": "Body of Individuals", "L": "Local Authority",
    "J": "Artificial Juridical Person", "G": "Government",
}  # fmt: skip
STATES = {
    "01": "Jammu & Kashmir", "02": "Himachal Pradesh", "03": "Punjab", "04": "Chandigarh",
    "05": "Uttarakhand", "06": "Haryana", "07": "Delhi", "08": "Rajasthan", "09": "Uttar Pradesh",
    "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh", "13": "Nagaland", "14": "Manipur",
    "15": "Mizoram", "16": "Tripura", "17": "Meghalaya", "18": "Assam", "19": "West Bengal",
    "20": "Jharkhand", "21": "Odisha", "22": "Chhattisgarh", "23": "Madhya Pradesh",
    "24": "Gujarat", "26": "Dadra & Nagar Haveli and Daman & Diu", "27": "Maharashtra",
    "29": "Karnataka", "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu",
    "34": "Puducherry", "35": "Andaman & Nicobar Islands", "36": "Telangana",
    "37": "Andhra Pradesh", "38": "Ladakh", "97": "Other Territory", "99": "Centre Jurisdiction",
}  # fmt: skip
PIN_REGION = {
    "1": "Delhi, Haryana, Punjab, Himachal Pradesh, Jammu & Kashmir, Chandigarh",
    "2": "Uttar Pradesh, Uttarakhand",
    "3": "Rajasthan, Gujarat, Daman & Diu, Dadra & Nagar Haveli",
    "4": "Maharashtra, Goa, Madhya Pradesh, Chhattisgarh",
    "5": "Andhra Pradesh, Telangana, Karnataka",
    "6": "Kerala, Tamil Nadu, Puducherry, Lakshadweep",
    "7": "West Bengal, Odisha, Assam, North-East, Andaman & Nicobar",
    "8": "Bihar, Jharkhand",
    "9": "Army Post Office / Field Post Office",
}


def gstin_check_char(first14: str) -> str:
    total = 0
    for i, ch in enumerate(first14):
        product = _B36.index(ch) * (1 if i % 2 == 0 else 2)
        total += product // 36 + product % 36
    return _B36[(36 - total % 36) % 36]


def _pan(v: str) -> tuple[bool, dict, str]:
    if not _PAN.fullmatch(v):
        return False, {}, "PAN is 5 letters, 4 digits, 1 letter (e.g. ABCPE1234F)."
    holder = PAN_HOLDER.get(v[3])
    if holder is None:
        return False, {}, f"4th character '{v[3]}' is not a valid holder type."
    return True, {"holder_type": holder}, ""


def _gstin(v: str) -> tuple[bool, dict, str]:
    m = _GSTIN.fullmatch(v)
    if not m:
        return False, {}, "GSTIN is 15 characters: state code, PAN, entity no., 'Z', check digit."
    state, pan = STATES.get(m[1]), m[2]
    if state is None:
        return False, {}, f"Unknown state code {m[1]}."
    if pan[3] not in PAN_HOLDER:
        return False, {}, "Embedded PAN has an invalid holder type."
    if gstin_check_char(v[:14]) != v[14]:
        return False, {}, "Checksum character does not match."
    return True, {"state": state, "pan": pan, "holder_type": PAN_HOLDER[pan[3]]}, ""


def _ifsc(v: str) -> tuple[bool, dict, str]:
    m = _IFSC.fullmatch(v)
    if not m:
        return (
            False,
            {},
            "IFSC is 4 letters, the digit 0, then 6 letters/digits (e.g. SBIN0001234).",
        )
    return True, {"bank_code": m[1], "branch_code": m[2]}, ""


def _pin(v: str) -> tuple[bool, dict, str]:
    if not _PIN.fullmatch(v):
        return False, {}, "PIN code is 6 digits and cannot start with 0."
    return True, {"region": PIN_REGION[v[0]]}, ""


_VALIDATORS: dict[str, Callable[[str], tuple[bool, dict, str]]] = {
    "pan": _pan,
    "gstin": _gstin,
    "ifsc": _ifsc,
    "pincode": _pin,
}


def validate(kind: IdKind, value: str) -> dict[str, Any]:
    normalized = re.sub(r"\s+", "", value).upper()
    ok, details, reason = _VALIDATORS[kind](normalized)
    out: dict[str, Any] = {"kind": kind, "valid": ok, "normalized": normalized}
    return out | (details if ok else {"reason": reason})
