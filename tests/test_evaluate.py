import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from generate_synthetic_cvs import generate  # noqa: E402
from pii_guard import Detector  # noqa: E402
from pii_guard.evaluate import evaluate  # noqa: E402


class EvalSmokeTests(unittest.TestCase):
    def test_generator_is_deterministic(self):
        a = generate(5, 123, "dev")
        b = generate(5, 123, "dev")
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))

    def test_gold_spans_point_at_real_text(self):
        for d in generate(40, 7, "test"):
            for sp in d["spans"]:
                self.assertTrue(d["text"][sp["start"]:sp["end"]].strip(), (d["id"], sp))

    def test_quality_floor_and_origin_gap(self):
        docs = generate(120, 99, "test")
        full = evaluate(docs, Detector())
        base = evaluate(docs, Detector(name_strategies={"gazetteer"}))
        self.assertGreaterEqual(full["micro"]["recall"], 0.97)
        self.assertGreaterEqual(full["micro"]["precision"], 0.97)
        self.assertLess(full["leak_rate_direct_identifiers"], 0.02)
        # taban çizgisi (yalnızca ad sözlüğü) sözlük dışı kökenlerde belirgin biçimde daha kötü olmalı
        self.assertLess(base["name_recall_by_origin"]["ermenice"]["recall"], 0.2)
        self.assertGreater(full["name_recall_by_origin"]["ermenice"]["recall"], 0.9)


if __name__ == "__main__":
    unittest.main()
