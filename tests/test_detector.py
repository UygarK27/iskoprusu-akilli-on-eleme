import unittest

from pii_guard import Detector, Sanitizer


def labels(text, **kw):
    return [(s.label, text[s.start:s.end]) for s in Detector(**kw).detect(text)]


class ContactTests(unittest.TestCase):
    def test_email_and_obfuscated(self):
        self.assertIn(("EPOSTA", "ayse.kaya@gmail.com"), labels("Mail: ayse.kaya@gmail.com"))
        got = labels("Mail: ayse.kaya [at] gmail [dot] com")
        self.assertTrue(any(l == "EPOSTA" for l, _ in got), got)

    def test_phone_formats_do_not_leak_prefix(self):
        for raw in ["0532 123 45 67", "+90 (532) 123-45-67", "0 (551) 480 68 11", "0 5 3 2 1 2 3 4 5 6 7"]:
            out = Sanitizer().sanitize(f"Tel: {raw}\n").text
            self.assertEqual(out.strip(), "Tel: [TELEFON]", (raw, out))

    def test_phone_does_not_cross_lines(self):
        text = "Sertifika No: AB-2020-445566\n- 2019 yılında tamamlandı"
        self.assertFalse([l for l, _ in labels(text) if l == "TELEFON"])

    def test_tckn_only_if_checksum_valid(self):
        self.assertIn(("TC_KIMLIK", "10000000146"), labels("Kimlik: 10000000146"))
        self.assertFalse([l for l, _ in labels("Sipariş no 12345678901 hazır") if l == "TC_KIMLIK"])

    def test_address_requires_number(self):
        self.assertTrue([l for l, _ in labels("Adres: Atatürk Mah. Gül Sok. No: 5/3 Kadıköy/İstanbul") if l == "ADRES"])
        self.assertFalse([l for l, _ in labels("Cumhuriyet Mahallesi'nde eğitim verdim.") if l == "ADRES"])


class NameTests(unittest.TestCase):
    def test_title_chain_is_not_a_name(self):
        got = labels("Referanslar\n- Prof. Dr. Ozan Kılıç, Ece Hastanesi\n")
        self.assertIn(("AD_SOYAD", "Ozan Kılıç"), got)
        self.assertNotIn(("AD_SOYAD", "Dr"), got)

    def test_organisation_names_are_not_people(self):
        for text in ["Deniz Bank - Analist (2018 - 2020)", "Can Holding A.Ş.", "Yıldız Teknik Üniversitesi, Bilgisayar"]:
            self.assertFalse([l for l, _ in labels("\n\n\n\n\n" + text) if l == "AD_SOYAD"], text)

    def test_header_name_non_gazetteer_origin(self):
        # Sözlükte olmayan ad, başlık satırı stratejisiyle yakalanır
        self.assertIn(("AD_SOYAD", "Hrant Manukyan"), labels("Hrant Manukyan\nVeri Analisti\nTelefon: 0532 123 45 67"))

    def test_gazetteer_only_baseline_misses_non_gazetteer_name(self):
        text = "Hrant Manukyan\nVeri Analisti\n"
        self.assertFalse(labels(text, name_strategies={"gazetteer"}))

    def test_signature_and_cue(self):
        self.assertIn(("AD_SOYAD", "Rojhat Demir"), labels("Saygılarımla,\nRojhat Demir\n"))
        self.assertIn(("AD_SOYAD", "Delal Kaya"), labels("Çalışma arkadaşım Delal Kaya ile çalıştım."))
        self.assertIn(("AD_SOYAD", "Rojhat Demir"), labels("Saygılarımla,\nRojhat Demir ve ekibi\n"))


class ProxyTests(unittest.TestCase):
    def test_labeled_special_fields_are_dropped_whole_line(self):
        out = Sanitizer().sanitize("Medeni Durum: Evli\nKan Grubu: A Rh+\nPython, SQL\n").text
        self.assertEqual(out, "[KALDIRILDI]\n[KALDIRILDI]\nPython, SQL\n")

    def test_free_text_proxy_only_first_person(self):
        self.assertTrue(labels("Askerliğimi tamamladım."))
        self.assertFalse(labels("Askerlik danışmanlığı yapan bir portalın testinde yer aldım."))
        self.assertFalse(labels("Evli çiftlere yönelik bir platformun arka yüzünü geliştirdim."))
        self.assertTrue(labels("Evli ve iki çocuk annesiyim, 34 yaşında."))


class KnownLimitations(unittest.TestCase):
    """Bilinen kör noktalar. Bu testler bilerek BAŞARISIZ olmayı beklenir (expectedFailure);
    biri düzelirse test 'beklenmeyen başarı' verir ve README/rapor güncellenmelidir."""

    @unittest.expectedFailure
    def test_unknown_name_in_free_text_without_cue(self):
        self.assertIn(("AD_SOYAD", "Hilal Demir"), labels("Projeyi Hilal Demir ile birlikte yürüttük."))

    @unittest.expectedFailure
    def test_lowercase_name(self):
        self.assertIn(("AD_SOYAD", "hilal demir"), labels("iletişim: hilal demir"))

    @unittest.expectedFailure
    def test_spelled_out_phone(self):
        self.assertTrue(labels("beş üç iki bir iki üç dört beş altı yedi"))


class GateTests(unittest.TestCase):
    def test_allow(self):
        self.assertEqual(Sanitizer().sanitize("Python ve SQL ile raporlama yaptım.").gate, "ALLOW")

    def test_allow_with_review_on_special_category(self):
        r = Sanitizer().sanitize("Kan Grubu: A Rh+\nPython")
        self.assertEqual(r.gate, "ALLOW_WITH_REVIEW")
        self.assertNotIn("A Rh+", r.text)

    def test_audit_record_has_no_raw_values(self):
        r = Sanitizer().sanitize("Mail: ayse.kaya@gmail.com Tel: 0532 123 45 67")
        rec = str(r.audit_record())
        self.assertNotIn("ayse", rec)
        self.assertNotIn("532", rec)

    def test_pseudonym_mode_is_stable_and_keyed(self):
        a = Sanitizer(mode="pseudonym", key=b"k1").sanitize("ayse@x.com").text
        b = Sanitizer(mode="pseudonym", key=b"k1").sanitize("ayse@x.com").text
        c = Sanitizer(mode="pseudonym", key=b"k2").sanitize("ayse@x.com").text
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertNotIn("ayse", a)

    def test_block_when_residual_identifier_survives(self):
        class BlindOnceDetector(Detector):
            """İlk geçişte e-postayı 'kaçıran' dedektör; kalıntı denetimi (2. geçiş) bunu yakalamalı."""
            calls = 0

            def detect(self, text):
                BlindOnceDetector.calls += 1
                if BlindOnceDetector.calls == 1:
                    return []
                return super().detect(text)

        r = Sanitizer(detector=BlindOnceDetector()).sanitize("Mail: ayse@x.com")
        self.assertEqual(r.gate, "BLOCK")


if __name__ == "__main__":
    unittest.main()
