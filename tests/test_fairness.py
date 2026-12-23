import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import fairness_demo as F  # noqa: E402


class FairnessDemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r1 = F.run(7)
        cls.r2 = F.run(7)

    def test_deterministic(self):
        self.assertEqual(self.r1["A_naif_tiklama_modeli"]["dengesiz_etki_cinsiyet(kadin/erkek)"],
                         self.r2["A_naif_tiklama_modeli"]["dengesiz_etki_cinsiyet(kadin/erkek)"])

    def test_naive_model_reproduces_injected_bias_without_gender_column(self):
        a = self.r1["A_naif_tiklama_modeli"]
        self.assertLess(a["dengesiz_etki_cinsiyet(kadin/erkek)"], 0.8)   # 4/5 kuralı ihlali
        self.assertLess(a["dengesiz_etki_yas(min/max)"], 0.8)

    def test_criteria_score_passes_four_fifths(self):
        b = self.r1["B_olcut_tabanli_skor"]
        self.assertGreaterEqual(b["dengesiz_etki_cinsiyet(kadin/erkek)"], 0.8)
        self.assertGreaterEqual(b["dengesiz_etki_yas(min/max)"], 0.8)


if __name__ == "__main__":
    unittest.main()
