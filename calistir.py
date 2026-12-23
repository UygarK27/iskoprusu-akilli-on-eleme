"""Tek komutla demo:  python calistir.py

Her şeyi sırayla çalıştırır ve sonucu ekrana yazar (yaklaşık 15 saniye):
  1) birim testleri            2) PII Guard canlı demosu (önce/sonra)
  3) ölçüm (test kümesi)       4) adillik simülasyonu (numpy varsa)
Çıktı dosyaları repodaki raporları ezmez; `cikti/` klasörüne yazılır (git'e eklenmez).

Seçenekler:  --acma  (HTML raporunu tarayıcıda açma)
Gereksinim:  Python >= 3.10. Yalnızca adillik adımı için `pip install numpy`.
"""

import argparse
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "cikti"
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
sys.stdout.reconfigure(encoding="utf-8")
if os.name == "nt":
    os.system("chcp 65001 > nul")  # Windows konsolunda Türkçe karakterler için


def run(args, show=None):
    """Alt süreci çalıştırır; (başarılı mı, birleşik çıktı satırları) döner."""
    p = subprocess.run([sys.executable, *args], cwd=ROOT, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = (p.stdout + p.stderr).splitlines()
    if show is not None:
        for line in lines[:show] if show else lines:
            print("   " + line)
    return p.returncode == 0, lines


def baslik(n, metin):
    print(f"\n{'=' * 78}\n[{n}/4] {metin}\n{'=' * 78}")


def main():
    ap = argparse.ArgumentParser(description="İşKöprüsü Akıllı Ön Eleme — tek komutla demo")
    ap.add_argument("--acma", action="store_true", help="HTML raporunu tarayıcıda açma")
    a = ap.parse_args()
    if sys.version_info < (3, 10):
        sys.exit(f"Python >= 3.10 gerekir (bulunan: {sys.version.split()[0]}).")
    OUT.mkdir(exist_ok=True)
    sonuc = {}

    baslik(1, "Birim testleri (29 test; 3'ü bilinen sınırlılığı belgeleyen beklenen başarısızlık)")
    ok, lines = run(["-m", "unittest", "discover", "-s", "tests", "-t", "."])
    print("   " + " | ".join(l for l in lines[-3:] if l.strip()))
    sonuc["testler"] = ok

    baslik(2, "Canlı demo: sentetik CV -> buluta giden metin (kapı kararı ile)")
    html = OUT / "demo.html"
    ok, lines = run(["-m", "pii_guard", "demo", "--n", "1", "--seed", "5", "--html", str(html)], show=0)
    sonuc["demo"] = ok and html.exists()

    baslik(3, "Ölçüm: 600 sentetik CV (test kümesi), tam dedektör ve ad-sözlüğü taban çizgisi")
    ok, lines = run(["-m", "pii_guard", "eval", "--data", "data/synthetic/cv_test.jsonl", "--out", str(OUT / "degerlendirme_test")])
    for l in lines:
        if l.startswith(("## ", "- Mikro", "- Doğrudan", "- Belge")):
            print("   " + l)
    sonuc["olcum"] = ok

    baslik(4, "Adillik simülasyonu: tıklamayla eğitilmiş model vs. ölçüt tabanlı skor (sentetik)")
    try:
        import numpy  # noqa: F401
    except ImportError:
        print("   numpy kurulu değil; bu adım atlandı. Kurmak için:  pip install numpy")
        sonuc["adillik"] = None
    else:
        ok, lines = run(["tools/fairness_demo.py", "--out", str(OUT / "adillik")])
        for l in lines:
            if l.startswith("|") and not l.startswith("|---"):
                print("   " + l)
        sonuc["adillik"] = ok

    print(f"\n{'=' * 78}\nÖZET")
    for ad, durum in sonuc.items():
        print(f"   {ad:<8} {'ATLANDI' if durum is None else ('TAMAM' if durum else 'HATA')}")
    print(f"\nHTML önce/sonra raporu: {html}")
    print(f"Ayrıntılı ölçüm raporları: {OUT / 'degerlendirme_test.md'}  ·  {OUT / 'adillik.md'}")
    if not a.acma and html.exists():
        try:
            webbrowser.open(html.as_uri())
        except Exception:
            pass
    sys.exit(0 if all(v is not False for v in sonuc.values()) else 1)


if __name__ == "__main__":
    main()
