"""Komut satırı:

  python -m pii_guard mask  --in cv.txt [--mode placeholder|pseudonym] [--html rapor.html]
  python -m pii_guard demo  [--n 3] [--seed 5] [--html demo.html]      (sentetik CV üretip maskeler)
  python -m pii_guard eval  --data data/synthetic/cv_test.jsonl [--out reports/evaluation]
"""

import argparse
import json
import sys
from pathlib import Path

from . import Detector, Sanitizer
from .evaluate import evaluate, load_jsonl, render_markdown
from .report import build_report


def _yaz(yol, icerik):
    """Dosyayı yazar; üst klasör yoksa oluşturur (temiz klonda `cikti/` olmaz)."""
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(icerik, encoding="utf-8")


def _cmd_mask(a):
    text = Path(a.infile).read_text(encoding="utf-8-sig") if a.infile != "-" else sys.stdin.read()
    san = Sanitizer(mode=a.mode)
    res = san.sanitize(text)
    print(res.text)
    print("\n--- denetim kaydı (ham değer içermez) ---", file=sys.stderr)
    print(json.dumps(res.audit_record(), ensure_ascii=False), file=sys.stderr)
    if a.html:
        spans = san.detector.detect(text)
        _yaz(a.html, build_report(a.infile, text, spans, res.text, res.gate, res.counts))
        print(f"HTML rapor: {a.html}", file=sys.stderr)


def _cmd_demo(a):
    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root / "tools"))
    from generate_synthetic_cvs import generate  # noqa: E402
    docs = generate(a.n, a.seed, "dev")
    san = Sanitizer(mode=a.mode)
    for d in docs:
        res = san.sanitize(d["text"])
        print("=" * 72)
        print(f"[{d['id']}] kapı: {res.gate}  bulgular: {res.counts}")
        print("-" * 30, "GİRDİ", "-" * 30)
        print(d["text"])
        print("-" * 30, "LLM'E GİDEN", "-" * 30)
        print(res.text)
    if a.html:
        d = docs[0]
        res = san.sanitize(d["text"])
        _yaz(a.html, build_report(f"Demo CV {d['id']}", d["text"], san.detector.detect(d["text"]),
                                  res.text, res.gate, res.counts))
        print(f"\nHTML rapor: {a.html}")


def _cmd_eval(a):
    docs = load_jsonl(a.data)
    full = evaluate(docs, Detector())
    base = evaluate(docs, Detector(name_strategies={"gazetteer"}))
    results = {"Tam dedektör (tüm ad stratejileri)": full, "Taban çizgisi: yalnızca ad sözlüğü": base}
    md = render_markdown(f"PII Guard ölçümü – {Path(a.data).name}", results)
    print(md)
    if a.out:
        _yaz(a.out + ".md", md)
        _yaz(a.out + ".json", json.dumps({"full": full, "baseline": base}, ensure_ascii=False, indent=2))
        print(f"\nYazıldı: {a.out}.md / {a.out}.json")


def main(argv=None):
    # Türkçe Windows konsolu (cp1254) bazı karakterleri yazamaz; çıktıyı UTF-8'e zorla.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="pii_guard", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("mask")
    m.add_argument("--in", dest="infile", required=True)
    m.add_argument("--mode", choices=["placeholder", "pseudonym"], default="placeholder")
    m.add_argument("--html")
    m.set_defaults(fn=_cmd_mask)
    d = sub.add_parser("demo")
    d.add_argument("--n", type=int, default=2)
    d.add_argument("--seed", type=int, default=5)
    d.add_argument("--mode", choices=["placeholder", "pseudonym"], default="placeholder")
    d.add_argument("--html")
    d.set_defaults(fn=_cmd_demo)
    e = sub.add_parser("eval")
    e.add_argument("--data", required=True)
    e.add_argument("--out")
    e.set_defaults(fn=_cmd_eval)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
