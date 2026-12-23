"""Sunum slaytlarını (8 dk + 4 dk soru) üretir:  python sunum/build_sunum.py

Çıktı:  sunum/sunum.pptx   (PowerPoint'te açılır, düzenlenebilir; konuşma notları her slaytın notlarındadır)
Gereksinim:  pip install python-pptx pillow

Aynı geometriden bir PNG önizlemesi de çizilir (sunum/onizleme/, git'e eklenmez); metin kutularına sığmayan
metin varsa uyarı verir. Önizleme PowerPoint'in birebir kopyası değildir; yaklaşık bir denetimdir.
"""

import re
import sys
from pathlib import Path

from lxml import etree
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
ARCH = REPO / "docs" / "architecture"
OUT = ROOT / "sunum.pptx"
PREV = ROOT / "onizleme"

W, H = 13.333, 7.5
PX = 100  # önizleme: inç başına piksel
FONTS_DIR = Path("C:/Windows/Fonts")

# ---- renkler (petrol/yeşil: yönetişim "kapı" teması; amber = dikkat/kapı, kırmızı = risk) ----
INK, TEAL, MINT = "10242B", "1F6F6B", "DCEEEA"
AMBER, AMBER_T, RED, RED_T = "D99A1E", "FFF1D0", "B3402F", "F8E6E2"
TEXT, MUTED, CARD, WHITE, GRAY = "1D2B2F", "5B6B6F", "F1F5F4", "FFFFFF", "A9B4B6"

HEAD, BODY, MONO = "Cambria", "Calibri", "Consolas"
LINE_FACTOR = {HEAD: 1.18, BODY: 1.22, MONO: 1.18}

TOTAL = 9


def rgb(h):
    return RGBColor.from_string(h)


def tup(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


_font_cache = {}


def pil_font(name, bold, size_pt):
    key = (name, bold, round(size_pt * 4))
    if key not in _font_cache:
        px = size_pt / 72 * PX
        files = {
            (BODY, False): "calibri.ttf", (BODY, True): "calibrib.ttf",
            (HEAD, False): "cambria.ttc", (HEAD, True): "cambriab.ttf",
            (MONO, False): "consola.ttf", (MONO, True): "consolab.ttf",
        }
        _font_cache[key] = ImageFont.truetype(str(FONTS_DIR / files[(name, bold)]), size=max(1, round(px)))
    return _font_cache[key]


def parse_bold(t):
    """'a **b** c' -> [('a ', False), ('b', True), (' c', False)]"""
    parts = t.split("**")
    return [(p, i % 2 == 1) for i, p in enumerate(parts) if p != ""]


def layout_lines(segments, font, size, width_in, base_bold):
    """Açgözlü satır kaydırma. Dönüş: satırlar = [[(sözcük, kalın, önceki_boşluk_px)]]"""
    width = width_in * PX
    reg, bld = pil_font(font, False, size), pil_font(font, True, size)
    space_w = reg.getlength(" ")
    lines, cw, pend, too_long = [[]], 0.0, False, False
    for text, bold in segments:
        bold = bold or base_bold
        f = bld if bold else reg
        for tok in re.findall(r"\S+|\s+", text):
            if tok.isspace():
                pend = bool(lines[-1])
                continue
            w = f.getlength(tok)
            sp = space_w if pend and lines[-1] else 0
            if lines[-1] and cw + sp + w > width:
                lines.append([])
                cw, sp = 0.0, 0
            if w > width:
                too_long = True
            lines[-1].append((tok, bold, sp, w))
            cw += sp + w
            pend = False
    return lines, too_long


class Slide:
    def __init__(self, deck, bg, num, section):
        self.deck, self.num = deck, num
        self.s = deck.prs.slides.add_slide(deck.prs.slide_layouts[6])
        self.s.background.fill.solid()
        self.s.background.fill.fore_color.rgb = rgb(bg)
        self.img = Image.new("RGB", (round(W * PX), round(H * PX)), tup(bg))
        self.d = ImageDraw.Draw(self.img)
        self.bg = bg
        self.warn = []

    # ---------------------------------------------------------------- şekiller
    def rect(self, x, y, w, h, fill, radius=0.0, line=None, name=None):
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
        sh = self.s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        if radius:
            sh.adjustments[0] = min(0.5, radius / min(w, h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
        if line:
            sh.line.color.rgb = rgb(line)
            sh.line.width = Pt(1)
        else:
            sh.line.fill.background()
        sh.shadow.inherit = False
        if name:
            sh.name = name
        box = [x * PX, y * PX, (x + w) * PX, (y + h) * PX]
        if radius:
            self.d.rounded_rectangle(box, radius=radius * PX, fill=tup(fill), outline=tup(line) if line else None, width=1)
        else:
            self.d.rectangle(box, fill=tup(fill), outline=tup(line) if line else None)
        return sh

    def ellipse(self, x, y, d, fill, name=None):
        sh = self.s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
        sh.line.fill.background()
        sh.shadow.inherit = False
        if name:
            sh.name = name
        self.d.ellipse([x * PX, y * PX, (x + d) * PX, (y + d) * PX], fill=tup(fill))

    def arrow(self, x, y, w, h, fill, direction="right", name=None):
        kind = MSO_SHAPE.RIGHT_ARROW if direction == "right" else MSO_SHAPE.DOWN_ARROW
        sh = self.s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
        sh.line.fill.background()
        sh.shadow.inherit = False
        if name:
            sh.name = name
        X, Y, X2, Y2 = x * PX, y * PX, (x + w) * PX, (y + h) * PX
        if direction == "right":
            pts = [(X, Y + h * PX * .3), (X + w * PX * .55, Y + h * PX * .3), (X + w * PX * .55, Y),
                   (X2, (Y + Y2) / 2), (X + w * PX * .55, Y2), (X + w * PX * .55, Y + h * PX * .7), (X, Y + h * PX * .7)]
        else:
            pts = [(X + w * PX * .3, Y), (X + w * PX * .7, Y), (X + w * PX * .7, Y + h * PX * .5), (X2, Y + h * PX * .5),
                   ((X + X2) / 2, Y2), (X, Y + h * PX * .5), (X + w * PX * .3, Y + h * PX * .5)]
        self.d.polygon(pts, fill=tup(fill))

    def image(self, path, x, y, w, h, alt):
        pic = self.s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        pic._element.nvPicPr.cNvPr.set("descr", alt)
        im = Image.open(path).convert("RGB").resize((round(w * PX), round(h * PX)))
        self.img.paste(im, (round(x * PX), round(y * PX)))
        self.d.rectangle([x * PX, y * PX, (x + w) * PX, (y + h) * PX], outline=tup("C9D3D1"))

    # ---------------------------------------------------------------- metin
    def text(self, x, y, w, h, paras, size=16, color=TEXT, bold=False, font=BODY, align="l", valign="t",
             mx=0.08, my=0.04, name=None):
        """paras: str veya [str | dict(t, size, color, bold, font, bullet, after, align)]  (**kalın** desteklenir)"""
        if isinstance(paras, str):
            paras = [paras]
        paras = [{"t": p} if isinstance(p, str) else dict(p) for p in paras]

        tb = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            tb.name = name
        tf = tb.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = Inches(mx)
        tf.margin_top = tf.margin_bottom = Inches(my)
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[valign]

        blocks, total_h = [], 0.0
        for i, p in enumerate(paras):
            psize, pcolor = p.get("size", size), p.get("color", color)
            pbold, pfont = p.get("bold", bold), p.get("font", font)
            pal, bullet = p.get("align", align), p.get("bullet", False)
            after = p.get("after", 0)
            indent = 0.3 if bullet else 0.0

            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[pal]
            para.space_after = Pt(after)
            segs = parse_bold(p["t"])
            for t, b in segs:
                r = para.add_run()
                r.text = t
                f = r.font
                f.size, f.name = Pt(psize), pfont
                f.bold = bool(b or pbold)
                f.color.rgb = rgb(pcolor)
                r._r.get_or_add_rPr().set("lang", "tr-TR")
            if bullet:
                pPr = para._p.get_or_add_pPr()
                pPr.set("marL", str(int(Inches(indent))))
                pPr.set("indent", str(-int(Inches(indent))))
                bf = etree.SubElement(pPr, qn("a:buFont"))
                bf.set("typeface", "Arial")
                bc = etree.SubElement(pPr, qn("a:buChar"))
                bc.set("char", "•")

            lines, too_long = layout_lines(segs, pfont, psize, w - 2 * mx - indent, pbold)
            lh = psize * LINE_FACTOR[pfont] / 72
            ph = len(lines) * lh
            if too_long:
                self.warn.append(f"sözcük satıra sığmıyor: {p['t'][:40]!r}")
            blocks.append((lines, psize, pcolor, pfont, pal, bullet, indent, lh, after))
            total_h += ph + (after / 72 if i < len(paras) - 1 else 0)

        avail = h - 2 * my
        if total_h > avail + 0.005:
            self.warn.append(f"TAŞMA ({total_h:.2f} > {avail:.2f} inç): {paras[0]['t'][:50]!r}")

        # önizleme çizimi
        y0 = y + my + ({"t": 0, "m": (avail - total_h) / 2, "b": avail - total_h}[valign])
        cy = y0
        for lines, psize, pcolor, pfont, pal, bullet, indent, lh, after in blocks:
            for li, line in enumerate(lines):
                if not line:
                    continue
                lw = sum(sp + wd for _, _, sp, wd in line)
                inner_x, inner_w = x + mx + indent, w - 2 * mx - indent
                cx = inner_x * PX + {"l": 0, "c": (inner_w * PX - lw) / 2, "r": inner_w * PX - lw}[pal]
                if bullet and li == 0:
                    self.d.text(((x + mx) * PX, cy * PX), "•", font=pil_font(BODY, False, psize), fill=tup(pcolor))
                for tok, b, sp, wd in line:
                    cx += sp
                    self.d.text((cx, cy * PX), tok, font=pil_font(pfont, b, psize), fill=tup(pcolor))
                    cx += wd
                cy += lh
            cy += after / 72

    def notes(self, t):
        self.s.notes_slide.notes_text_frame.text = t

    # ---------------------------------------------------------------- ortak çerçeve
    def frame(self, kicker, title):
        self.text(0.6, 0.34, 9, 0.32, kicker.upper(), size=13, color=TEAL, bold=True, mx=0, name="Bölüm etiketi")
        self.text(0.6, 0.62, 12.1, 0.8, title, size=36, color=INK, bold=True, font=HEAD, mx=0, valign="m", name="Başlık")
        self.text(0.6, 7.02, 8, 0.3, "İşKöprüsü Akıllı Ön Eleme · Uygar Keçeli · 221401023", size=11, color=MUTED, mx=0, name="Altbilgi")
        self.text(11.7, 7.02, 1.03, 0.3, f"{self.num} / {TOTAL}", size=11, color=MUTED, align="r", mx=0, name="Slayt no")

    def save_preview(self):
        PREV.mkdir(exist_ok=True)
        self.img.save(PREV / f"slayt-{self.num:02d}.png")


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
        cp = self.prs.core_properties
        cp.title = "İşKöprüsü Akıllı Ön Eleme — Yönetişim Dosyası sunumu"
        cp.author = "Uygar Keçeli"
        cp.subject = "Yapay Zeka için Veri Yönetişimi ve Etik Çerçeveler · Dönem Projesi"
        cp.language = "tr-TR"
        self.slides = []

    def new(self, bg=WHITE, section=""):
        s = Slide(self, bg, len(self.slides) + 1, section)
        self.slides.append(s)
        return s


# =================================================================== İÇERİK
deck = Deck()

# ---- 1 · Kapak ------------------------------------------------------------------------------
s = deck.new(INK)
s.text(0.7, 0.55, 8, 0.35, "YAPAY ZEKA İÇİN VERİ YÖNETİŞİMİ VE ETİK ÇERÇEVELER · 2026-27 GÜZ", size=13, color="9CC9C3", bold=True, mx=0)
s.text(0.7, 1.7, 7.3, 2.3, ["İşKöprüsü", "Akıllı Ön Eleme"], size=54, color=WHITE, bold=True, font=HEAD, mx=0, name="Başlık")
s.text(0.7, 4.0, 7.6, 1.0, ["Yüksek riskli bir işe alım YZ sisteminin", "yönetişim tasarımı"], size=24, color="BFE0DB", mx=0)
s.text(0.7, 5.35, 7.3, 1.2, [{"t": "Uygar Keçeli · 221401023", "bold": True, "size": 20, "color": WHITE, "after": 4},
                              {"t": "Vaka B · İz B (mimari + çalışan bileşen)", "size": 16, "color": "BFE0DB", "after": 2},
                              {"t": "Tüm sayısal sonuçlar sentetik veriye dayanır.", "size": 14, "color": "9CC9C3"}], mx=0)
# sağ: CV -> kapı -> karar
bx, bw = 8.65, 4.0
s.rect(bx, 1.55, bw, 1.15, "2A3D44", radius=0.18, name="Kutu: ham CV")
s.text(bx, 1.55, bw, 1.15, [{"t": "Ham CV", "bold": True, "size": 20, "color": WHITE}, {"t": "ad, telefon, medeni durum…", "size": 14, "color": "BFE0DB"}],
       align="c", valign="m")
s.arrow(bx + bw / 2 - 0.25, 2.8, 0.5, 0.5, "9CC9C3", "down")
s.rect(bx, 3.4, bw, 1.15, AMBER, radius=0.18, name="Kutu: PII Guard")
s.text(bx, 3.4, bw, 1.15, [{"t": "PII Guard kapısı", "bold": True, "size": 20, "color": INK}, {"t": "maskele · kaldır · engelle", "size": 14, "color": INK}],
       align="c", valign="m")
s.arrow(bx + bw / 2 - 0.25, 4.65, 0.5, 0.5, "9CC9C3", "down")
s.rect(bx, 5.25, bw, 1.15, TEAL, radius=0.18, name="Kutu: karar")
s.text(bx, 5.25, bw, 1.15, [{"t": "Ölçüt skoru + insan gözetimi", "bold": True, "size": 20, "color": WHITE}, {"t": "gerekçeli, sürümlü, itiraz edilebilir", "size": 14, "color": "DCEEEA"}],
       align="c", valign="m")
s.notes("""Okuyucu notu: Vaka B (İşKöprüsü Akıllı Ön Eleme), İz B (mimari diyagramlar + çalışan yönetişim bileşeni). Sağdaki şema özet: CV buluta gitmeden önce PII Guard kapısından geçer; karar, ölçüte dayanan, gerekçeli ve itiraz edilebilir bir skorla verilir. Sayıların tamamı sentetik veriye dayanır.""")

# ---- 2 · Problem ve risk sınıfı ---------------------------------------------------------------
s = deck.new(WHITE)
s.frame("1 · Problem ve risk sınıfı", "Bu bir CV sıralaması: yüksek riskli YZ")
cw = (12.13 - 0.5) / 3
stats = [("~4 milyon", "özgeçmiş ve ~25 bin işveren; bulut LLM ile 5 cümlelik özet"),
         ("Annex III 4(a)", "AI Act: işe alımda başvuru filtreleme ve sıralama yüksek risklidir"),
         ("Art. 6(3)", "adayları profillediği için “yüksek risk değil” istisnası uygulanamaz")]
for i, (big, lab) in enumerate(stats):
    x = 0.6 + i * (cw + 0.25)
    s.rect(x, 1.5, cw, 1.7, CARD, radius=0.15, name=f"Kart {i + 1}")
    s.text(x + 0.15, 1.58, cw - 0.3, 0.7, big, size=34, color=TEAL, bold=True, font=HEAD, valign="m")
    s.text(x + 0.15, 2.28, cw - 0.3, 0.86, lab, size=15, color=TEXT)
half = (12.13 - 0.25) / 2
s.rect(0.6, 3.45, half, 3.0, WHITE, radius=0.15, line="C9D3D1", name="Kutu: riskler")
s.text(0.75, 3.52, half - 0.3, 0.45, "Kim için risk?", size=20, color=INK, bold=True, font=HEAD)
s.text(0.75, 4.0, half - 0.3, 2.4, [
    {"t": "**Aday:** haksız dışlanma, kişisel verinin buluta gitmesi, itiraz edememe", "bullet": True, "after": 6},
    {"t": "**İşveren İK uzmanı:** “sistem öyle dedi” yanlılığı", "bullet": True, "after": 6},
    {"t": "**İşKöprüsü (sağlayıcı):** yüksek riskli sistem yükümlülükleri (md. 9–15, 17, 72, 73)", "bullet": True}], size=18)
s.rect(0.6 + half + 0.25, 3.45, half, 3.0, MINT, radius=0.15, name="Kutu: kararlar")
s.text(0.75 + half + 0.25, 3.52, half - 0.3, 0.45, "Cevabımız: beş karar", size=20, color=INK, bold=True, font=HEAD)
s.text(0.75 + half + 0.25, 4.0, half - 0.3, 2.4, [
    {"t": "Etiket tıklama değil, **ölçüt kapsaması**", "bullet": True, "after": 6},
    {"t": "**Lakehouse + MDM**; her tablo sahipli, sözleşmeli", "bullet": True, "after": 6},
    {"t": "Buluta giden metin önce **PII Guard**’dan geçer", "bullet": True, "after": 6},
    {"t": "Sıralama öneridir: **itiraz ve kill switch** var", "bullet": True, "after": 6},
    {"t": "Hassas nitelikler **ayrı, kısıtlı depoda**", "bullet": True}], size=18)
s.text(0.6, 6.5, 12.13, 0.32, "Annex III uygulama tarihi: 2 Aralık 2027 (Reg. (AB) 2026/1744, Dijital Omnibus; EUR-Lex’ten doğrulandı). Tasarım tarihten bağımsız olarak şimdi uyumlu yapılmıştır.",
       size=12, color=MUTED, mx=0)
s.notes("""Ürün ~4 milyon özgeçmişi ilan ölçütlerine göre sıralıyor ve her aday için bulut LLM ile özet çıkarıyor.
AI Act Annex III 4(a) işe alımda başvuruları filtrelemeyi ve sıralamayı yüksek riskli sayıyor. Sistem kişileri profillediği için 6(3) istisnası da uygulanamıyor. Yani bu bir "iyi olur" değil, zorunluluk.
Sağdaki kutu yönetici özetindeki beş karar; bundan sonraki slaytlar bunları açıyor.
Not: Annex III tarihi Reg. (AB) 2026/1744 (Dijital Omnibus, 8 Temmuz 2026, OJ 24.7.2026) ile 2 Aralık 2027'ye ertelenmiştir; EUR-Lex'teki yayımlanmış metinden doğrulandı. Aynı düzenleme özel nitelikli veri istisnasını md. 10(5)'ten md. 4a'ya taşımıştır.""")

# ---- 3 · Taslaktaki sorunlar ------------------------------------------------------------------
s = deck.new(WHITE)
s.frame("1 · Ürün taslağı", "Taslaktaki beş sorun, beş karar")
s.text(0.6, 1.42, 5.5, 0.32, "ÜRÜN TASLAĞINDA", size=13, color=RED, bold=True, mx=0)
s.text(6.9, 1.42, 5.8, 0.32, "KARARIMIZ", size=13, color=TEAL, bold=True, mx=0)
rows = [
    ("Etiket: geçmiş işveren tıklamaları", "Etiket: ilan ölçütlerinin kapsanma oranı; tıklama yalnızca izlenir"),
    ("İlk 50 + “daha düşük uygunluk” etiketi", "“Sıralama Dışı Adaylar”: eşit erişim, belirsizlik aralığı, itiraz hakkı"),
    ("Pazarlama: “yapay zeka ile tarafsız işe alım”", "İddia kaldırılır; ölçülen ve doğrulanabilir adillik metrikleri"),
    ("İlanlarda “genç ve dinamik” gibi ifadeler", "İlan linter: yasaklı ifadeyle ilan yayımlanamaz"),
    ("Platform davranış verisi (cihaz, saat, hız)", "Skor girdisi değildir; kullanılmaz"),
]
for i, (a, b) in enumerate(rows):
    y = 1.8 + i * 0.96
    s.rect(0.6, y, 5.6, 0.8, RED_T, radius=0.12, name=f"Sorun {i + 1}")
    s.text(0.72, y, 5.4, 0.8, a, size=16, valign="m")
    s.arrow(6.3, y + 0.2, 0.5, 0.4, GRAY, "right")
    s.rect(6.9, y, 5.83, 0.8, MINT, radius=0.12, name=f"Karar {i + 1}")
    s.text(7.02, y, 5.6, 0.8, b, size=16, valign="m")
s.notes("""Ürün taslağında dört sorun hemen göze çarpıyor, hepsine bir karar bağladım.
1) Etiket tıklama olursa model işverenin geçmiş yanlılığını öğrenir; "tıklandı" demek "uygun" demek değil. Etiketi ilan ölçütlerinin kapsanma oranı yaptık.
2) "Daha düşük uygunluk" etiketi damgalıyor; bunun yerine "Sıralama Dışı Adaylar" listesi, eşit erişim ve itiraz hakkı.
3) "Tarafsız" demek ölçülmemiş bir vaat; kaldırdık, ölçtüğümüzü yayımlıyoruz.
4) İlanlardaki "genç ve dinamik" gibi ifadeler ayrımcılığı kaynağında üretiyor; ilan linter ile yayın engelleniyor.
5) Cihaz, saat, hız gibi davranış verisi skora girmiyor.
Bunların hepsi dosyanın Bölüm 1.4 tablosunda ve ilgili ADR'lerde.""")

# ---- 4 · Mimari -------------------------------------------------------------------------------
s = deck.new(WHITE)
s.frame("2 · Mimari", "Mimari: her karar geriye izlenebilir")
items = [("Lakehouse + MDM", "bronze → silver → gold; zaman yolculuğu: bir sıralama, o günkü veriyle yeniden çıkarılabilir."),
         ("PII Guard, LLM’den önce", "kişisel veriyi maskeler, hassas alanı kaldırır; ALLOW / REVIEW / BLOCK kararı verir."),
         ("Karar Günlüğü", "skor, kural, veri ve LLM sürümü ile geçersiz kılma kaydı tutulur; ham kişisel değer tutulmaz."),
         ("Adillik Denetim Deposu ayrı", "cinsiyet, yaş bandı, bölge yalnızca gönüllü beyanla; model ve işveren göremez.")]
for i, (lead, desc) in enumerate(items):
    y = 1.55 + i * 1.3
    s.ellipse(0.6, y + 0.05, 0.55, TEAL, name=f"Rozet {i + 1}")
    s.text(0.6, y + 0.05, 0.55, 0.55, str(i + 1), size=20, color=WHITE, bold=True, align="c", valign="m", mx=0, my=0)
    s.text(1.3, y, 5.9, 1.15, [{"t": lead, "bold": True, "size": 20, "color": INK, "font": HEAD, "after": 2}, {"t": desc, "size": 15}], mx=0.05)
iw = 5.0 * 1894 / 1984
s.image(ARCH / "02-container.png", 12.73 - iw, 1.5, iw, 5.0, "C4 Seviye 2 konteyner diyagramı: veri hattı, karar ve açıklama, yönetişim")
s.text(12.73 - iw - 0.5, 6.52, iw + 0.5, 0.3, "C4 Seviye 2 · Yönetişim Dosyası Ek-A", size=12, color=MUTED, align="r", mx=0)
s.notes("""Mimaride dört şeye dikkat çekiyorum.
1) Lakehouse + MDM: ham dosya bronze'da, ayrıştırılmış alanlar silver'da, yapılandırılmış profil gold'da. Zaman yolculuğu sayesinde "bu sıralama nasıl çıktı?" sorusuna o günkü veriyle cevap verebiliyoruz.
2) PII Guard LLM çağrısından önce duruyor. Birazdan canlı göstereceğim.
3) Karar Günlüğü her skorun hangi kural, veri ve LLM sürümüyle üretildiğini tutuyor; ham kişisel değer yok.
4) Cinsiyet, yaş bandı gibi hassas nitelikler yalnızca adilliği ölçmek için, gönüllü beyanla, ayrı bir depoda duruyor.
Sağdaki diyagram C4 seviye 2; seviye 1 ve veri akışı/soyağacı diyagramları dosyanın ekinde.""")

# ---- 5 · Kalite ve üstveri --------------------------------------------------------------------
s = deck.new(WHITE)
s.frame("3–4 · Kalite ve üstveri", "Kalite sorunu aynı zamanda adillik sorunu")
cw = (12.13 - 0.44) / 3
dims = [("Bütünlük", "≥ %95", "CV’den zorunlu alanlar (deneyim, beceri) çıkarıldı · M1"),
        ("Doğruluk", "≥ %97", "Haftalık 200 CV’lik elle doğrulanmış altın örneklem · M2"),
        ("Tutarlılık", "≥ %90", "Okul ve işveren adı standart MDM kaydına eşlendi · M3")]
for i, (nm, val, lab) in enumerate(dims):
    x = 0.6 + i * (cw + 0.22)
    s.rect(x, 1.5, cw, 2.2, CARD, radius=0.15, name=f"Boyut {nm}")
    s.text(x + 0.15, 1.56, cw - 0.3, 0.5, nm, size=22, color=INK, bold=True, font=HEAD)
    s.text(x + 0.15, 2.05, cw - 0.3, 0.75, val, size=40, color=TEAL, bold=True, font=HEAD, valign="m")
    s.text(x + 0.15, 2.82, cw - 0.3, 0.82, lab, size=15)
s.rect(0.6, 3.95, 12.13, 1.05, AMBER_T, radius=0.15, name="M4 uyarısı")
s.text(0.78, 3.95, 11.8, 1.05, [{"t": "M4 · Gruplar arası kalite farkı ≤ 3 puan", "bold": True, "size": 20, "color": INK, "font": HEAD, "after": 2},
                                 {"t": "Dosya biçimi, dil, yurtiçi/yurtdışı kırılımında fark aşılırsa skor “düşük güven” işaretlenir ve Risk ve Uyum uyarılır.", "size": 16}],
       valign="m")
cw3 = (12.13 - 0.44) / 3
meta = [("İş sözlüğü", "10 terim; her terimin sahibi tanımı değiştirme yetkisine sahiptir"),
        ("Veri sözleşmesi", "8 alan: sahiplik, alan, KPI, kullanım amacı (izinli/yasak), erişim, soyağacı, kalite SLA, YZ durumu"),
        ("Soyağacı", "“Bu sıralama nasıl çıktı?” ve “bu veri buluta gitti mi?” sorularını cevaplar")]
for i, (hd, tx) in enumerate(meta):
    x = 0.6 + i * (cw3 + 0.22)
    s.rect(x, 5.25, cw3, 1.45, WHITE, radius=0.15, line="C9D3D1", name=f"Üstveri {hd}")
    s.text(x + 0.12, 5.3, cw3 - 0.24, 1.35, [{"t": hd, "bold": True, "size": 20, "color": INK, "font": HEAD, "after": 2}, {"t": tx, "size": 16}])
s.notes("""Kalite için en kritik üç boyutu seçtim: bütünlük, doğruluk, tutarlılık. Her biri metrik, eşik, eylem ve sahip içeriyor; eşiği Veri Sahibi belirliyor.
Asıl mesaj M4: bir alan bazı gruplarda sistematik olarak daha kötü çıkarılıyorsa o gruplar daha düşük skor alır. Yani kalite sorunu aynı zamanda adillik sorunu. Bu yüzden gruplar arası kalite farkını ayrıca ölçüyoruz.
Üstveri tarafında 10 terimlik iş sözlüğü, 8 alanlı veri sözleşmesi ve uçtan uca soyağacı var.
(Veri sözleşmesinin 8 alanı: sahiplik, alan, KPI ilişkisi, kullanım amacı, erişim seviyesi, soyağacı, kalite SLA, YZ kullanım durumu; Bölüm 4.2 ve contracts/ klasöründeki YAML.)""")

# ---- 6 · RACI ---------------------------------------------------------------------------------
s = deck.new(WHITE)
s.frame("5 · Sahiplik ve RACI", "Kim hesap verir? Her satırda tek A")
racirows = [("Kalite eşiklerini belirleme", "Veri Sahibi"), ("Skor / özet sürümünü yayına alma", "Model Sahibi"),
            ("Kill switch ve geri çekme kararı", "Model Sahibi"), ("Adillik ölçümü ve haftalık rapor", "Risk ve Uyum"),
            ("KVKK dayanağı, bulut LLM sözleşmesi", "Hukuk"), ("Aday itirazını inceleme ve yanıtlama", "Aday Destek"),
            ("İlan linter kuralları", "Ürün Müdürü")]
s.text(0.6, 1.42, 4.6, 0.32, "KARAR / FAALİYET", size=13, color=MUTED, bold=True, mx=0)
s.text(5.5, 1.42, 2.6, 0.32, "HESAP VEREN (A)", size=13, color=MUTED, bold=True, mx=0)
for i, (a, who) in enumerate(racirows):
    y = 1.8 + i * 0.66
    s.rect(0.6, y, 7.5, 0.56, CARD, radius=0.1, name=f"Faaliyet {i + 1}")
    s.text(0.72, y, 4.7, 0.56, a, size=16, valign="m")
    ms = who == "Model Sahibi"
    s.rect(5.5, y + 0.07, 2.45, 0.42, TEAL if ms else MINT, radius=0.2, name=f"A: {who}")
    s.text(5.5, y + 0.07, 2.45, 0.42, who, size=15, bold=True, color=WHITE if ms else INK, align="c", valign="m", mx=0, my=0)
s.rect(8.5, 1.5, 4.23, 4.95, INK, radius=0.18, name="İlkeler")
s.text(8.7, 1.62, 3.85, 4.7, [
    {"t": "Üç ilke", "bold": True, "size": 22, "font": HEAD, "color": WHITE, "after": 10},
    {"t": "**11 faaliyet, 9 rol;** her satırda tam bir hesap veren (A)", "size": 18, "color": "DCEEEA", "bullet": True, "after": 8},
    {"t": "**Modeli yapan ≠ hesap veren:** Veri Bilimci geliştirir, Model Sahibi hesap verir", "size": 18, "color": "DCEEEA", "bullet": True, "after": 8},
    {"t": "Model Sahibi **YZ Ürün Lideri’dir, Ürün Müdürü değil:** takvim baskısı ile kill switch aynı kişide toplanmaz", "size": 18, "color": "DCEEEA", "bullet": True}])
s.notes("""Roller yeni kadro değil, mevcut unvanlara atanan hesap verebilirlikler (non-invasive yaklaşım).
Tablodan sadece üç şeyi vurguluyorum: her satırda tek bir "A" var; modeli geliştiren Veri Bilimci ile hesap veren Model Sahibi aynı kişi değil; Model Sahibi'ni Ürün Müdürü yapmadık, çünkü takvim baskısını taşıyan kişi kill switch'i de elinde tutmamalı.
Tam 11 satırlık RACI ve çatışma listesi dosyanın Bölüm 5'inde.""")

# ---- 7 · Canlı demo ---------------------------------------------------------------------------
s = deck.new(WHITE)
s.frame("6 · Çalışan bileşen", "Canlı demo: buluta giden metin")
mono = {"font": MONO, "size": 13, "color": "E6F2EF"}
s.rect(0.6, 1.5, 6.3, 1.85, "0F1C21", radius=0.12, name="Terminal: girdi")
s.text(0.75, 1.54, 6.0, 0.3, "GİRDİ · sentetik CV (özet)", size=12, color="9CC9C3", bold=True)
s.text(0.75, 1.86, 6.0, 1.45, [dict(t=t, **mono) for t in ["AZAD KURT", "Phone: 0 (312) 355 93 16", "Email: a_kurt@yahoo.com",
                                                          "GitHub: github.com/azadkurt", "Marital Status: Married", "Nationality: Turkish"]])
s.arrow(3.5, 3.38, 0.5, 0.36, TEAL, "down")
s.rect(0.6, 3.78, 6.3, 1.85, "0F1C21", radius=0.12, name="Terminal: çıktı")
s.text(0.75, 3.82, 6.0, 0.3, "LLM’E GİDEN · kapı kararı: ALLOW_WITH_REVIEW", size=12, color="F0C060", bold=True)
s.text(0.75, 4.14, 6.0, 1.45, [dict(t=t, **mono) for t in ["[AD_SOYAD]", "Phone: [TELEFON]", "Email: [EPOSTA]",
                                                          "GitHub: [URL_PROFIL]", "[KALDIRILDI]", "[KALDIRILDI]"]])
stats = [("%0,29", TEAL, MINT, "doğrudan tanımlayıcı sızıntısı: tam dedektör, 600 sentetik CV (test)"),
         ("%18,16", RED, RED_T, "aynı testte yalnızca ad sözlüğü (taban çizgisi)"),
         ("0,00", RED, RED_T, "taban çizgisinde Türkçe dışı adların yakalanma oranı")]
for i, (big, col, bgc, lab) in enumerate(stats):
    y = 1.5 + i * 1.43
    s.rect(7.25, y, 5.48, 1.3, bgc, radius=0.15, name=f"Ölçüm {i + 1}")
    s.text(7.4, y + 0.0, 5.2, 0.7, big, size=36, color=col, bold=True, font=HEAD, valign="m")
    s.text(7.4, y + 0.7, 5.2, 0.56, lab, size=14)
s.rect(0.6, 5.8, 4.1, 0.62, INK, radius=0.12, name="Komut")
s.text(0.6, 5.8, 4.1, 0.62, "python calistir.py", size=20, color=WHITE, bold=True, font=MONO, align="c", valign="m", mx=0, my=0)
s.text(4.9, 5.8, 7.83, 0.62, "Tek komut: testler, demo, ölçüm ve adillik simülasyonu (yaklaşık 15 sn). Ayrıntı: README.md", size=15, valign="m")
s.text(0.6, 6.5, 12.13, 0.38, "Sentetik veri, iyimser ölçüm: sızıntı hedefi (0) karşılanmadı; kaçanlar serbest metindeki sözlük dışı adlardır.",
       size=13, color=MUTED, mx=0)
s.notes("""Demo adımları (gönüllü / hoca için):
1) Proje klasöründe:  python calistir.py   (≈ 15 sn; testler, demo, ölçüm, adillik; çıktılar cikti/ klasörüne yazılır, tarayıcıda cikti/demo.html açılır)
2) Tek tek: python -m pii_guard demo --n 1 --seed 5 --html cikti/demo.html   |   python -m pii_guard eval --data data/synthetic/cv_test.jsonl --out cikti/degerlendirme_test
3) Ne görülmeli: ad/telefon/e-posta/GitHub maskelenir; medeni durum ve uyruk satırları KALDIRILIR; kapı kararı ALLOW_WITH_REVIEW (hassas içerik bulundu ve kaldırıldı).
4) Ölçüm: tam dedektör ile yalnızca ad sözlüğü taban çizgisi yan yana; taban çizgisi Türkçe dışı kökenli adlarda 0,00 yakalıyor: koruma eşit değil.
5) Dürüstlük: sayılar iyimser (veriyi ve kuralları aynı taraf yazdı); sızıntı hedefi 0 karşılanmadı, bu G2 yayın kapısı olarak belgede yazılı.
Yedek: reports/demo.html ve reports/degerlendirme_test.md önceden üretilmiştir.""")

# ---- 8 · Adillik simülasyonu ------------------------------------------------------------------
s = deck.new(WHITE)
s.frame("7 · Eğitim verisi ve yanlılık", "Tıklama etiketi yanlılığı öğrenir")
cd = CategoryChartData()
cd.categories = ["Cinsiyet (kadın / erkek)", "Yaş (en düşük / en yüksek)"]
series = [("A · tıklamayla eğitilmiş", (0.26, 0.16), RED), ("B · ölçüt skoru", (0.94, 0.97), TEAL), ("Referans: gerçek beceri", (1.01, 0.95), GRAY)]
for nm, vals, _ in series:
    cd.add_series(nm, vals)
gx, gy, gw, gh = 0.6, 1.5, 7.5, 5.0
gf = s.s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(gx), Inches(gy), Inches(gw), Inches(gh), cd)
gf.name = "Grafik: dengesiz etki oranı"
gf._element.nvGraphicFramePr.cNvPr.set("descr", "Dengesiz etki oranı: tıklamayla eğitilmiş model cinsiyette 0,26 ve yaşta 0,16; ölçüt skoru 0,94 ve 0,97")
ch = gf.chart
ch.has_title = False
ch.font.size, ch.font.name = Pt(14), BODY
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14)
va = ch.value_axis
va.minimum_scale, va.maximum_scale, va.major_unit = 0, 1.2, 0.2
va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = rgb("DDE5E3")
va.format.line.fill.background()
va.tick_labels.font.size = Pt(14)
va.tick_labels.number_format, va.tick_labels.number_format_is_linked = "0.0", False
ch.category_axis.tick_labels.font.size = Pt(14)
ch.category_axis.format.line.color.rgb = rgb("A9B4B6")
plot = ch.plots[0]
plot.gap_width, plot.overlap = 70, -8
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format, dl.number_format_is_linked = "0.00", False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size, dl.font.bold = Pt(14), True
for ser, (_, _, colr) in zip(plot.series, series):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = rgb(colr)
# önizleme: basit sütunlar
px0, py0, pw, ph = (gx + 0.55) * PX, (gy + 0.25) * PX, (gw - 0.75) * PX, (gh - 1.15) * PX
for k in range(7):
    yy = py0 + ph - ph * k / 6
    s.d.line([(px0, yy), (px0 + pw, yy)], fill=tup("DDE5E3"))
    s.d.text((px0 - 38, yy - 9), f"{k * 0.2:.1f}", font=pil_font(BODY, False, 14), fill=tup(MUTED))
for ci in range(2):
    gx0 = px0 + pw * ci / 2
    for si, (nm, vals, colr) in enumerate(series):
        bw_ = pw / 2 / 3 * 0.78
        bx_ = gx0 + (pw / 2) * 0.11 + si * (bw_ + 6)
        top = py0 + ph - ph * vals[ci] / 1.2
        s.d.rectangle([bx_, top, bx_ + bw_, py0 + ph], fill=tup(colr))
        s.d.text((bx_ + bw_ / 2 - 16, top - 24), f"{vals[ci]:.2f}", font=pil_font(BODY, True, 14), fill=tup(TEXT))
    s.d.text((gx0 + pw / 4 - 70, py0 + ph + 6), ["Cinsiyet (kadın / erkek)", "Yaş (en düşük / en yüksek)"][ci], font=pil_font(BODY, False, 14), fill=tup(MUTED))
for si, (nm, _, colr) in enumerate(series):
    lx = px0 + si * 205
    s.d.rectangle([lx, (gy + gh - 0.3) * PX, lx + 12, (gy + gh - 0.3) * PX + 12], fill=tup(colr))
    s.d.text((lx + 18, (gy + gh - 0.3) * PX - 4), nm, font=pil_font(BODY, False, 14), fill=tup(TEXT))
s.text(8.45, 1.5, 4.28, 5.0, [
    {"t": "Cinsiyet ve yaş sütunu **yok**, model yine de **0,26**’ya düştü (eşik 0,80)", "bullet": True, "after": 9},
    {"t": "Vekilleri öğrendi: askerlik beyanı **+0,54**, mezuniyet yılından türeyen 45+ göstergesi **−0,79**", "bullet": True, "after": 9},
    {"t": "Geri besleme turlarında oran 0,31 → 0,25: **büyümedi, düzelmedi de**", "bullet": True, "after": 9},
    {"t": "Ölçüt tabanlı skor: **0,94**", "bullet": True}], size=18)
s.text(8.45, 6.2, 4.28, 0.65, "Sentetik; gruplar arasında gerçek beceri farkı yok. DI < 0,80 alarm.", size=12, color=MUTED)
s.notes("""Bu slayt neden tıklama etiketi kullanmadığımın kanıtı; ama sentetik bir mekanizma gösterimi, gerçek dünya ölçümü değil.
Kurgu: gruplar arasında gerçek beceri farkı YOK; ben bilerek geçmiş işveren yanlılığı koydum. Tıklamalarla eğitilmiş model, cinsiyet ve yaş sütunu olmadan bile kadın/erkek seçilme oranını 0,26'ya düşürüyor (4/5 kuralı eşiği 0,80). Yaşta 0,16. Nedeni vekil değişkenler: askerlik beyanı, mezuniyet yılından türeyen yaş göstergesi.
Ölçüt tabanlı skor 0,94 ve 0,97 veriyor, gerçek beceriyi bilen referansa yakın.
Dürüst not: Geri besleme döngüsünün yanlılığı büyüteceğini bekliyordum; simülasyonda büyütmedi, seviyeyi korudu. Belgede de gerçek sonucu yazdım.
Tek tohumla üretildi: büyüklükler tahmin, yön ve mekanizma önemli.""")

# ---- 9 · Kapılar, riskler, yapmayacaklarımız --------------------------------------------------
s = deck.new(WHITE)
s.frame("8 · Model kartı, izleme ve sonuç", "Kapılar, açık riskler, yapmayacaklarımız")
cw = (12.13 - 0.44) / 3
cols = [("Yapmayacaklarımız", RED_T, RED, [
            "Otomatik red eşiği koymayacağız",
            "“Tarafsız” demeyeceğiz: ölçmeden iddia yok",
            "Skoru LLM’e bırakmayacağız",
            "Tıklamayla eğitmeyeceğiz",
            "Özel nitelikli veri toplamayacağız"]),
        ("Açık riskler", AMBER_T, "8A5A00", [
            "Sızıntı hedefi (0) sentetik veride bile tutmadı: %0,29",
            "Tüm sayılar sentetik ve iyimser",
            "Gönüllü beyan seçilim yanlılığı taşır"])]
for i, (hd, bgc, hc, its) in enumerate(cols):
    x = 0.6 + i * (cw + 0.22)
    s.rect(x, 1.5, cw, 4.45, bgc, radius=0.15, name=hd)
    s.text(x + 0.15, 1.58, cw - 0.3, 0.5, hd, size=22, color=hc, bold=True, font=HEAD)
    s.text(x + 0.15, 2.15, cw - 0.3, 3.75, [{"t": t, "bullet": True, "after": 8} for t in its], size=18)
x = 0.6 + 2 * (cw + 0.22)
s.rect(x, 1.5, cw, 4.45, MINT, radius=0.15, name="Yayın kapıları")
s.text(x + 0.15, 1.58, cw - 0.3, 0.5, "Yayın kapıları", size=22, color=TEAL, bold=True, font=HEAD)
s.text(x + 0.15, 2.1, cw - 0.3, 0.85, "10", size=44, color=INK, bold=True, font=HEAD, valign="m")
s.text(x + 0.15, 2.9, cw - 0.3, 3.0, [
    {"t": "yayın kapısı tanımlı, hiçbiri henüz kapanmadı: hukuk imzası, gerçek örneklemle PII ölçümü, gölge modda adillik, kill switch tatbikatı…", "after": 7},
    {"t": "Kademeli yayın: **gölge → pilot → genel**; kapılar Model Sahibi’nde", "bullet": True}], size=17)
s.rect(0.6, 6.12, 12.13, 0.72, INK, radius=0.15, name="Kapanış")
s.text(0.75, 6.12, 11.8, 0.72, "Çalıştırmak için: python calistir.py  ·  ayrıntı: README.md", size=22, color=WHITE, bold=True, font=HEAD, valign="m", align="c")
s.notes("""Son slayt: neyi yapmayacağımız, neyi bilmediğimiz ve neyin yayından önce kapanması gerektiği.
Yapmayacaklarımız: otomatik red yok, "tarafsız" iddiası yok, skor LLM'e bırakılmıyor, tıklamayla eğitim yok, özel nitelikli veri toplanmıyor.
Açık riskler: PII sızıntı hedefi sıfır sentetik veride bile tutmadı; adlar serbest metinde kaçabiliyor. Sayıların hepsi sentetik ve iyimser.
Yayın için 10 kapı tanımladım (hukuk, PII ölçümü, adillik, bağımsız altın küme, kill switch tatbikatı, ilan linter, aday portalı, rol atamaları, model kartı, pazarlama dili) ve şu an hiçbiri kapanmış değil. Gölge, pilot, genel diye kademeli gidilir.
--- OLASI SORULAR VE KISA CEVAPLAR (docs/sunum-akisi.md'de daha uzun liste var) ---
• Neden tıklama etiketi değil? → "Tıklandı" ≠ "uygun"; işveren yanlılığını öğrenir. Simülasyon 0,26 → 0,94.
• Maskeleme anonimleştirme midir? → Hayır; maskelenmiş CV hâlâ kişisel veri olabilir (okul + yıl + şirket birleşimi).
• Sonuçlar neden bu kadar iyi? → İyimser: veriyi ve kuralları ben yazdım; geliştirme kümesindeki 1,000 bir uyarıydı; testte bile kaçanlar var.
• Kodun hangi kısmını siz yazdınız? → Dürüst cevap: YZ yardımıyla hazırlandı; ben inceledim, şu testi/ADR'yi şöyle genişlettim (commit geçmişine ve YZ günlüğüne bakın).""")

# ---- kaydet / denetle -------------------------------------------------------------------------
deck.prs.save(OUT)
bad = 0
for sl in deck.slides:
    sl.save_preview()
    for w_ in sl.warn:
        bad += 1
        print(f"  UYARI slayt {sl.num}: {w_}")
print(f"{OUT.name}: {len(deck.slides)} slayt kaydedildi; önizleme: {PREV.name}/ ; uyarı: {bad}")
