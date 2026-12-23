"""Biçim doğrulayıcılar: yalnızca regex ile bulunan aday dizgilerin gerçekten
TC kimlik no / IBAN / telefon olup olmadığını denetler (yanlış pozitifleri azaltır)."""

import re


def valid_tckn(s: str) -> bool:
    """T.C. kimlik numarası algoritması (11 hane, ilk hane 0 olamaz, iki sağlama hanesi)."""
    if not re.fullmatch(r"[1-9]\d{10}", s):
        return False
    d = [int(c) for c in s]
    d10 = ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10
    d11 = sum(d[:10]) % 10
    return d[9] == d10 and d[10] == d11


def valid_iban_tr(s: str) -> bool:
    """TR IBAN: 26 karakter ve mod-97 sağlaması."""
    s = re.sub(r"\s+", "", s).upper()
    if not re.fullmatch(r"TR\d{24}", s):
        return False
    rearranged = s[4:] + s[:4]
    numeric = "".join(str(int(c, 36)) for c in rearranged)
    return int(numeric) % 97 == 1


def normalize_phone_digits(s: str):
    """Ulusal 10 haneli biçime indirger; telefon değilse None döndürür."""
    digits = re.sub(r"\D", "", s)
    if digits.startswith("0090"):
        digits = digits[4:]
    elif digits.startswith("90") and len(digits) >= 12:
        digits = digits[2:]
    if digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10 and digits[0] in "2345":
        return digits
    return None


def valid_phone_tr(s: str) -> bool:
    return normalize_phone_digits(s) is not None
