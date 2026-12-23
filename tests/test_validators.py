import unittest

from pii_guard import validators as V


class ValidatorTests(unittest.TestCase):
    def test_tckn_checksum(self):
        self.assertTrue(V.valid_tckn("10000000146"))      # bilinen geçerli TEST numarası
        self.assertFalse(V.valid_tckn("10000000147"))     # sağlama basamağı bozuk
        self.assertFalse(V.valid_tckn("01234567890"))     # 0 ile başlayamaz
        self.assertFalse(V.valid_tckn("1234"))

    def test_iban_tr(self):
        self.assertTrue(V.valid_iban_tr("TR33 0006 1005 1978 6457 8413 26"))  # yaygın dokümantasyon örneği
        self.assertFalse(V.valid_iban_tr("TR33 0006 1005 1978 6457 8413 27"))

    def test_phone(self):
        for ok in ["0532 123 45 67", "+90 532 123 45 67", "0 (212) 123 45 67", "5321234567"]:
            self.assertTrue(V.valid_phone_tr(ok), ok)
        for bad in ["1234567890", "0132 123 45 67", "123"]:
            self.assertFalse(V.valid_phone_tr(bad), bad)


if __name__ == "__main__":
    unittest.main()
