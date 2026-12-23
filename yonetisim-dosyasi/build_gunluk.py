"""Yapay Zeka Kullanım Günlüğü (docs/ai-kullanim-gunlugu.md) -> yatay A4 PDF.

Kullanım:  python build_gunluk.py        (build.py ile aynı bağımlılıklar: markdown, pymupdf, Edge/Chrome)
Çıktı:     yapay-zeka-kullanim-gunlugu.pdf
"""

import sys
from pathlib import Path

import markdown

import build  # build.py: find_browser, to_pdf

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "docs" / "ai-kullanim-gunlugu.md"
OUT_HTML = ROOT / "yapay-zeka-kullanim-gunlugu.html"
OUT_PDF = ROOT / "yapay-zeka-kullanim-gunlugu.pdf"

CSS = """
@page { size: A4 landscape; margin: 12mm 12mm 14mm 12mm;
        @bottom-center { content: counter(page); font: 8pt 'Segoe UI', Arial, sans-serif; color: #666; } }
html { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 9.5pt; line-height: 1.38; color: #1d1d1f; }
h1 { font-size: 20pt; color: #0b3d6e; margin: 0 0 6pt; } h2 { font-size: 13pt; color: #0b3d6e; border-bottom: 2px solid #0b3d6e; margin: 14pt 0 5pt; break-after: avoid; }
blockquote { border-left: 3pt solid #b9770e; background: #fff8e8; margin: 6pt 0; padding: 4pt 10pt; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 8pt; font-size: 8.3pt; line-height: 1.3; }
th, td { border: 0.6pt solid #b5bcc7; padding: 2.5pt 4pt; vertical-align: top; text-align: left; }
th { background: #e8eef6; color: #0b3d6e; } tr { break-inside: avoid; } thead { display: table-header-group; }
code { font-family: Consolas, monospace; font-size: .92em; background: #f1f3f6; padding: 0 2pt; }
"""

body = markdown.markdown(SRC.read_text(encoding="utf-8-sig"), extensions=["tables", "sane_lists"])
OUT_HTML.write_text(f'<!doctype html><html lang="tr"><meta charset="utf-8"><title>Yapay Zeka Kullanım Günlüğü</title>'
                    f"<style>{CSS}</style><body>{body}</body></html>", encoding="utf-8")
build.to_pdf(OUT_HTML, OUT_PDF)
import pymupdf  # noqa: E402
print("Günlük PDF:", OUT_PDF.name, pymupdf.open(OUT_PDF).page_count, "sayfa")
