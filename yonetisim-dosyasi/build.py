"""Yönetişim Dosyası derleyici: bolumler/*.md -> HTML -> PDF (Edge/Chrome headless) -> içindekiler, sayfa no, yer imi.

Kullanım (PowerShell):
    pip install markdown pymupdf
    python build.py                # meta.json'daki grup no / üye adlarıyla PDF üretir

Çıktı: yonetisim-dosyasi.html ve yonetisim-dosyasi.pdf (bu klasörde)
Tarayıcı yolu: EDGE_PATH ortam değişkeni veya varsayılan Edge/Chrome konumları.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown
import pymupdf

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent  # yonetisim-dosyasi/ klasörü depo kökünün içindedir (docs/architecture kardeş klasör)
META = json.loads((ROOT / "meta.json").read_text(encoding="utf-8"))
OUT_HTML = ROOT / "yonetisim-dosyasi.html"
OUT_PDF = ROOT / "yonetisim-dosyasi.pdf"

BROWSERS = [os.environ.get("EDGE_PATH", ""),
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]

CSS = """
@page { size: A4; margin: 15mm 14mm 17mm 14mm;
        @bottom-center { content: counter(page); font: 8pt 'Segoe UI', Arial, sans-serif; color: #666; }
        @bottom-left { content: "Yönetişim Dosyası · İşKöprüsü Akıllı Ön Eleme"; font: 7.5pt 'Segoe UI', Arial, sans-serif; color: #999; } }
@page :first { @bottom-center { content: none } @bottom-left { content: none } }
* { box-sizing: border-box; }
html { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 10pt; line-height: 1.4; color: #1d1d1f; }
body { margin: 0; counter-reset: sec; }
h1 { font-size: 22pt; margin: 0 0 4pt; color: #0b3d6e; }
h2 { font-size: 13.5pt; color: #0b3d6e; border-bottom: 2px solid #0b3d6e; padding-bottom: 2pt; margin: 14pt 0 6pt; break-after: avoid; }
h2:not(.unnumbered) { counter-increment: sec; }
h2:not(.unnumbered)::before { content: "Bölüm " counter(sec) " — "; }
h3 { font-size: 10.5pt; color: #0b3d6e; margin: 9pt 0 3pt; break-after: avoid; }
p { margin: 3pt 0 5pt; text-align: left; }
ul, ol { margin: 2pt 0 5pt; padding-left: 15pt; } li { margin: 1.5pt 0; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 8pt; font-size: 8.5pt; line-height: 1.3; }
th, td { border: 0.6pt solid #b5bcc7; padding: 2pt 3.5pt; vertical-align: top; text-align: left; }
th { background: #e8eef6; color: #0b3d6e; font-weight: 600; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
code { font-family: Consolas, monospace; font-size: 0.92em; background: #f1f3f6; padding: 0 2pt; border-radius: 2pt; }
.assume { border-left: 3pt solid #b9770e; background: #fff8e8; padding: 3pt 8pt; margin: 6pt 0; break-inside: avoid; }
.assume p { margin: 0 0 2pt; } .assume ul { margin: 0; }
.nogo { border-left: 3pt solid #922b21; background: #fdeeee; padding: 3pt 8pt; margin: 6pt 0; break-inside: avoid; }
.nogo p { margin: 0; }
.mcard table { font-size: 8.1pt; }
.mcard td:first-child { width: 17%; font-weight: 600; background: #f6f8fb; }
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: space-between; page-break-after: always; }
.cover .band { background: #0b3d6e; color: #fff; padding: 26mm 14mm 14mm; margin: -15mm -14mm 0; }
.cover .band h1 { color: #fff; font-size: 27pt; line-height: 1.15; }
.cover .band .sub { font-size: 13pt; opacity: .92; margin-top: 6pt; }
.cover table { font-size: 10.5pt; width: 100%; margin-top: 14mm; } .cover td { padding: 6pt 8pt; border: 0.6pt solid #cfd6df; }
.cover td:first-child { width: 28%; background: #eef2f8; font-weight: 600; color: #0b3d6e; }
.ph { background: #fff2a8; padding: 0 3pt; border-radius: 2pt; }
.cover .note { font-size: 8.5pt; color: #555; }
.toc { page-break-after: always; } .toc h2 { margin-top: 0; }
.toc table { font-size: 10.5pt; } .toc td { border: none; border-bottom: 0.5pt dotted #999; padding: 4pt 2pt; } .toc td:last-child { text-align: right; width: 12%; }
.appx { page-break-before: always; } .appx h2 { margin-top: 0; }
.diagram { text-align: center; } .diagram img { max-width: 100%; max-height: 215mm; }
.caption { font-size: 8.4pt; color: #444; margin-top: 4pt; text-align: left; }
.small { font-size: 8pt; } .kaynak p { margin: 2pt 0; font-size: 8.4pt; }
"""


def read_md(name: str) -> str:
    return (ROOT / "bolumler" / name).read_text(encoding="utf-8")


def md_to_html(text: str) -> str:
    return markdown.markdown(text, extensions=["tables", "attr_list", "md_in_html", "sane_lists"])


def decorate(html: str) -> str:
    # "Varsayımlarımız." başlığı + liste -> kutu ; "Yapmayacaklarımız ..." paragrafı -> kutu
    html = re.sub(r"(<p><strong>Varsayımlarımız\.</strong></p>\s*<ul>.*?</ul>)", r'<div class="assume">\1</div>', html, flags=re.S)
    html = re.sub(r"(<p><strong>Yapmayacaklarımız ve nedeni\.</strong>.*?</p>)", r'<div class="nogo">\1</div>', html, flags=re.S)
    return html


def cover_html() -> str:
    uyeler = "<br>".join(f'<span class="ph">{u}</span>' if u.startswith("[") else u for u in META["uyeler"])
    grup = f'<span class="ph">{META["grup_no"]}</span>' if META["grup_no"].startswith("[") else META["grup_no"]
    repo = f'<span class="ph">{META["repo"]}</span>' if META["repo"].startswith("[") else META["repo"]
    return f"""<section class="cover"><div class="band">
<div style="font-size:11pt;letter-spacing:.5pt;opacity:.85">YAPAY ZEKA İÇİN VERİ YÖNETİŞİMİ VE ETİK ÇERÇEVELER · 2026-27 GÜZ · DÖNEM PROJESİ</div>
<h1 style="margin-top:14mm">Yönetişim Dosyası</h1><div class="sub">İşKöprüsü — Akıllı Ön Eleme (yüksek riskli işe alım YZ sistemi)</div></div>
<div><table>
<tr><td>Grup no</td><td>{grup}</td></tr>
<tr><td>{"Üye" if len(META["uyeler"]) == 1 else "Grup üyeleri"}</td><td>{uyeler}</td></tr>
<tr><td>Vaka</td><td>{META["vaka"]}</td></tr>
<tr><td>İz (çalışan çıktı)</td><td>{META["iz"]}</td></tr>
<tr><td>Depo</td><td>{repo}</td></tr>
<tr><td>Sürüm / tarih</td><td>{META["surum"]} · {META["tarih"]}</td></tr></table></div>
<div class="note"><b>Veri notu:</b> Bu dosyadaki ve depodaki tüm sayısal sonuçlar <b>sentetik</b> veriye dayanır; mekanizmayı gösterir, gerçek dünya performansı iddiası değildir. Hukuki dayanaklar ve tarihler Hukuk tarafından teyit edilmelidir.<br>
<b>Yapay zeka kullanımı:</b> Bu dosya ve depo Claude (Anthropic) yardımıyla hazırlanmıştır; ayrıntılar Yapay Zeka Kullanım Günlüğü'ndedir.</div></section>"""


def toc_html(entries, pages) -> str:
    rows = "".join(f"<tr><td>{t}</td><td>{pages.get(t, '–')}</td></tr>" for t in entries)
    return f'<section class="toc"><h2 class="unnumbered">İçindekiler</h2><table>{rows}</table>' \
           f'<p class="small">Gövde yönetici özeti, 8 bölüm ve sonuçtan oluşur; her bölüm "yapmayacaklarımız" ve "Varsayımlarımız" ile biter. Ekler (diyagramlar, kaynakça) sayfa sınırına dâhil değildir.</p></section>'


def appendix_html() -> str:
    def img(n):
        return os.path.relpath(REPO / "docs" / "architecture" / n, ROOT).replace(os.sep, "/")
    return f"""
<section class="appx"><h2 class="unnumbered">Ek-A · Diyagram 1 — Sistem bağlamı (C4 Seviye 1)</h2>
<div class="diagram"><img src="{img('01-context.svg')}"></div>
<p class="caption">Akıllı Ön Eleme yeni sistemdir; çekirdek platformdan olay alır, yalnızca <b>maskelenmiş</b> metni bulut LLM'e gönderir, kararı işveren verir. Kaynak: <code>docs/architecture/01-context.mmd</code></p></section>
<section class="appx"><h2 class="unnumbered">Ek-A · Diyagram 2 — Konteynerler (C4 Seviye 2)</h2>
<div class="diagram"><img src="{img('02-container.svg')}"></div>
<p class="caption">Mor: çalışan bileşenimiz <b>PII Guard</b>. Turuncu: yalnızca Risk ve Uyum'un eriştiği Adillik Denetim Deposu (ayrı yol). Yönetişim konteynerleri (izleme, katalog) veri hattından ayrıdır. Kaynak: <code>02-container.mmd</code></p></section>
<section class="appx"><h2 class="unnumbered">Ek-A · Diyagram 3 — Veri akışı ve soyağacı</h2>
<div class="diagram"><img src="{img('03-dataflow-lineage.svg')}"></div>
<p class="caption">Q1/Q2: kalite kapıları (Bölüm 3). Erişim düzeyleri katman başlıklarında. PII Guard'ın BLOCK kararı LLM çağrısını durdurur. Karar Günlüğü her sıralamanın sürümlerini tutar (md. 12). Kaynak: <code>03-dataflow-lineage.mmd</code></p></section>"""


def refs_html() -> str:
    refs = [
        "Ders materyalleri: Yapay Zeka için Veri Yönetişimi ve Etik Çerçeveler, 2026-27 Güz — Hafta 1–11 ders sunumları (Saltan, Ü. E.); Dönem Projesi Yönergesi.",
        "Avrupa Parlamentosu ve Konsey (2024). Regulation (EU) 2024/1689 (Yapay Zeka Tüzüğü / AI Act): Annex III md. 4(a); md. 6(3), 9–15, 17, 26, 50, 72, 73, 86. <i>Uygulama tarihleri (Dijital Omnibus değişikliği) EUR-Lex'ten teyit edilmelidir.</i>",
        "6698 sayılı Kişisel Verilerin Korunması Kanunu: md. 4, 5, 6, 7, 9, 10, 11, 12 (2024 değişiklikleri için güncel metne bakılmalıdır). KVKK Kurulu, Kişisel Veri İhlali Bildirimi kararı (2019/10) — 72 saat uygulaması için güncel durum teyit edilmelidir.",
        "Mitchell, M. vd. (2019). Model Cards for Model Reporting. <i>FAT* '19</i>.",
        "Gebru, T. vd. (2021). Datasheets for Datasets. <i>Communications of the ACM</i>, 64(12).",
        "Seiner, R. S. (2014). <i>Non-Invasive Data Governance</i>. Technics Publications.",
        "DAMA International (2017). <i>DAMA-DMBOK: Data Management Body of Knowledge</i> (2. baskı).",
        "Hardt, M., Price, E., Srebro, N. (2016). Equality of Opportunity in Supervised Learning. <i>NeurIPS</i>.",
        "Chouldechova, A. (2017). Fair prediction with disparate impact. <i>Big Data</i>, 5(2); Kleinberg, J., Mullainathan, S., Raghavan, M. (2017). Inherent Trade-Offs in the Fair Determination of Risk Scores. <i>ITCS</i>.",
        "Barocas, S., Selbst, A. D. (2016). Big Data's Disparate Impact. <i>California Law Review</i>, 104.",
        "ABD EEOC (1978). Uniform Guidelines on Employee Selection Procedures, 29 CFR 1607 (dörtte beş / four-fifths kuralı).",
        "Dastin, J. (2018). Amazon scraps secret AI recruiting tool that showed bias against women. Reuters.",
        "OpenLineage ve OpenMetadata projeleri — soyağacı ve katalog dokümantasyonu.",
        "PSI (Population Stability Index) 0,10 / 0,25 eşikleri: kredi skorlama uygulamasından yaygın pratik eşikleridir; kuruma özgü kalibre edilmelidir.",
    ]
    items = "".join(f"<p>[{i}] {r}</p>" for i, r in enumerate(refs, 1))
    return f'<section class="appx kaynak"><h2 class="unnumbered">Ek-B · Kaynakça</h2>{items}' \
           f'<p class="small"><b>Çalışan çıktı ve kanıt:</b> depo — <code>pii_guard/</code>, <code>tools/</code>, <code>tests/</code>, <code>reports/</code>, <code>docs/adr/</code>. Sentetik veri yöntemi: <code>data/synthetic/README.md</code>.</p></section>'


def build_html(pages=None):
    sections = []
    entries = []
    sec_no = 0
    body = ""
    for name in sorted(p.name for p in (ROOT / "bolumler").glob("*.md")):
        html = decorate(md_to_html(read_md(name)))
        for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", html):
            title = re.sub("<[^>]+>", "", m.group(1))
            if 'class="unnumbered"' in m.group(0):
                entries.append(title)
                continue
            sec_no += 1
            entries.append(f"Bölüm {sec_no} — {title}")
        body += html
    toc = toc_html(entries, pages or {})
    html = f"""<!doctype html><html lang="tr"><meta charset="utf-8"><title>Yönetişim Dosyası — İşKöprüsü Akıllı Ön Eleme</title>
<style>{CSS}</style><body>{cover_html()}{toc}<main>{body}</main>{appendix_html()}{refs_html()}</body></html>"""
    return html, entries


def find_browser():
    for b in BROWSERS:
        if b and Path(b).exists():
            return b
    sys.exit("Edge/Chrome bulunamadı; EDGE_PATH ortam değişkenini ayarlayın.")


def to_pdf(html_path: Path, pdf_path: Path):
    prof = tempfile.mkdtemp(prefix="yd_prof_")
    cmd = [find_browser(), "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--allow-file-access-from-files",
           "--no-pdf-header-footer", "--virtual-time-budget=15000", f"--print-to-pdf={pdf_path}", html_path.as_uri()]
    subprocess.run(cmd, capture_output=True, timeout=240)
    if not pdf_path.exists():
        sys.exit("PDF üretilemedi.")


def locate_pages(pdf_path: Path, entries):
    doc = pymupdf.open(pdf_path)
    pages = {}
    for e in entries:
        for i in range(2, len(doc)):  # kapak ve içindekiler sonrası
            text = re.sub(r"\s+", " ", doc[i].get_text())
            if e in text:
                pages[e] = i + 1
                break
    return pages, doc


def main():
    html, entries = build_html()
    OUT_HTML.write_text(html, encoding="utf-8")
    to_pdf(OUT_HTML, OUT_PDF)
    pages, doc = locate_pages(OUT_PDF, entries)
    doc.close()
    html, _ = build_html(pages)  # sayfa numaralı içindekiler (satır sayısı aynı => sayfalama değişmez)
    OUT_HTML.write_text(html, encoding="utf-8")
    to_pdf(OUT_HTML, OUT_PDF)
    pages, doc = locate_pages(OUT_PDF, entries)
    # yer imleri
    toc = [[1, "Kapak", 1], [1, "İçindekiler", 2]]
    toc += [[1, e, pages[e]] for e in entries if e in pages]
    for i in range(len(doc)):
        t = re.sub(r"\s+", " ", doc[i].get_text())
        for key in ("Ek-A · Diyagram 1", "Ek-A · Diyagram 2", "Ek-A · Diyagram 3", "Ek-B · Kaynakça"):
            if key in t and not any(x[1] == key for x in toc):
                toc.append([1, key, i + 1])
    doc.set_toc(toc)
    first_app = min([x[2] for x in toc if x[1].startswith("Ek-")] or [len(doc) + 1])
    body_start = pages[entries[0]] if entries and entries[0] in pages else 3
    # özet sayfası (Bölüm 1'den önce) gövdeye dâhil: içindekilerden sonraki ilk sayfa
    body_pages = first_app - 3
    doc.saveIncr() if False else doc.save(str(OUT_PDF) + ".tmp", garbage=3, deflate=True)
    doc.close()
    os.replace(str(OUT_PDF) + ".tmp", OUT_PDF)
    print(f"Toplam sayfa: {pymupdf.open(OUT_PDF).page_count}; gövde (özet + 8 bölüm) ≈ {body_pages} sayfa (sayfa 3–{first_app - 1}); ekler sayfa {first_app}+")
    print("Bölüm sayfaları:", pages)


if __name__ == "__main__":
    main()


