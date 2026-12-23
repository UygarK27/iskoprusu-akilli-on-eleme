"""Kural tabanlı tespit. Bağımlılık yok (yalnızca standart kütüphane).

Çıktı: Span listesi. Her Span bir etiket (label), bir kategori ve bir politika taşır:
  - politika "mask": kişisel veri -> tür etiketli yer tutucuyla değiştirilir ([TELEFON])
  - politika "drop": dolaylı hassas / özel nitelikli içerik -> tamamen kaldırılır ([KALDIRILDI])
"""

import re
from dataclasses import dataclass
from typing import Iterable, List, Optional, Set

from . import validators as V
from .lexicon import (FIELD_LABELS, FIRST_NAMES_FOLDED, FREE_TEXT_PROXY, ORG_WORDS_FOLDED,
                      SECTION_WORDS_FOLDED, TITLE_TOKENS, fold)

# etiket -> (kategori, politika, öncelik)
LABELS = {
    "TC_KIMLIK": ("kisisel", "mask", 10),
    "IBAN": ("kisisel", "mask", 9),
    "EPOSTA": ("kisisel", "mask", 8),
    "URL_PROFIL": ("kisisel", "mask", 8),
    "TELEFON": ("kisisel", "mask", 7),
    "ADRES": ("kisisel", "mask", 6),
    "AD_SOYAD": ("kisisel", "mask", 5),
    "DOGUM_TARIHI": ("dolayli_hassas", "drop", 4),
    "YAS": ("dolayli_hassas", "drop", 4),
    "MEDENI_DURUM": ("dolayli_hassas", "drop", 4),
    "ASKERLIK": ("dolayli_hassas", "drop", 4),
    "CINSIYET": ("dolayli_hassas", "drop", 4),
    "UYRUK": ("dolayli_hassas", "drop", 4),
    "FOTOGRAF": ("dolayli_hassas", "drop", 4),
    "DIN": ("ozel_nitelikli", "drop", 4),
    "KAN_GRUBU": ("ozel_nitelikli", "drop", 4),
    "SAGLIK_ENGEL": ("ozel_nitelikli", "drop", 4),
    "DERNEK_SENDIKA": ("ozel_nitelikli", "drop", 4),
}

ALL_NAME_STRATEGIES = frozenset({"gazetteer", "header", "labeled", "title", "signature", "reference", "cue"})

_UP = "A-ZÇĞİÖŞÜ"
_LO = "a-zçğıöşüâîû"
NAME_TOKEN = rf"(?:[{_UP}][{_LO}]+|[{_UP}]{{2,}})(?:[-'’][{_UP}{_LO}]+)*"
NAME_SEQ_RE = re.compile(rf"{NAME_TOKEN}(?:[ \t]+{NAME_TOKEN}){{1,4}}")
TOKEN_RE = re.compile(NAME_TOKEN)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}")
EMAIL_OBF_RE = re.compile(
    r"[A-Za-z0-9._%+\-]+\s*(?:\[at\]|\(at\)|\{at\}|\s+at\s+|\[@\])\s*[A-Za-z0-9\-]+"
    r"(?:\s*(?:\[dot\]|\(dot\)|\.)\s*[A-Za-z0-9\-]+)+", re.I)
URL_RE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:linkedin\.com/in|github\.com|behance\.net|medium\.com/@|twitter\.com|x\.com|"
    r"instagram\.com|kaggle\.com)/[\w\-./@%]+", re.I)
IBAN_RE = re.compile(r"\bTR\s?\d{2}(?:\s?\d{4}){5}\s?\d{2}\b", re.I)
TCKN_RE = re.compile(r"(?<![\d.])[1-9]\d{10}(?![\d])")
TCKN_LABELED_RE = re.compile(r"(?:T\.?C\.?\s*(?:Kimlik)?\s*(?:No|Numarası)|TCKN|Kimlik\s*No)\s*[:\-]?\s*(\d{11})", re.I)
PHONE_RE = re.compile(
    r"(?<![\d])(?:\+?[ \t]*90|0090)?[ \t\-.]*0?[ \t]*\(?[ \t]*0?[ \t]*[2-5]\d{2}[ \t]*\)?[ \t\-.]*\d{3}[ \t\-.]*\d{2}[ \t\-.]*\d{2}(?![\d])")
PHONE_SPACED_RE = re.compile(r"(?<![\d])0(?:\s[0-9]){10}(?![\d])")

ADDR_KEYWORD_RE = re.compile(
    r"\b(?:Mah\.?|Mahallesi|Mh\.?|Sok\.?|Sokak|Sokağı|Sk\.?|Cad\.?|Cadde(?:si)?|Cd\.?|Bulvarı|Blv\.?)(?=[\s.,/:]|$)",
    re.I)
ADDR_LABEL_RE = re.compile(r"^[ \t]*[-•*]?[ \t]*(?:Adres(?:im)?|Address|Ev\s*Adresi|İkamet(?:\s*Adresi)?)[ \t]*[:\-–][ \t]*(.+)$",
                           re.I | re.M)
_TITLE_ALT = "|".join(re.escape(t) for t in sorted(TITLE_TOKENS, key=len, reverse=True))
TITLE_RE = re.compile(
    rf"(?<![\wçğıöşüÇĞİÖŞÜ])(?:(?:{_TITLE_ALT})[ \t]+)+"
    rf"({NAME_TOKEN}(?:[ \t]+{NAME_TOKEN}){{0,2}})")
NAME_LABEL_RE = re.compile(
    rf"(?:^|\n)[ \t]*[-•*]?[ \t]*(?:Ad[ıi]?[ \t]*(?:ve[ \t]*)?Soyad[ıi]?|Adı|Ad|İsim|Name|Full[ \t]*Name|Aday)[ \t]*[:\-–][ \t]*"
    rf"({NAME_TOKEN}(?:[ \t]+{NAME_TOKEN}){{1,3}})")
SIGNATURE_RE = re.compile(
    rf"(?i:Saygılarımla|Saygılar|Sevgiler|Best\s+regards|Kind\s+regards|Regards)[,.]?[ \t]*\n[ \t]*"
    rf"({NAME_TOKEN}(?:[ \t]+{NAME_TOKEN}){{1,3}})")
REF_HEADING_RE = re.compile(r"^[ \t]*(?:Referans(?:lar)?|References)[ \t]*:?[ \t]*$", re.I | re.M)
REF_LINE_RE = re.compile(
    rf"^[ \t]*[-•*]?[ \t]*(?:(?:Prof|Doç|Dr|Öğr\.[ \t]*Gör)\.[ \t]+)*"
    rf"({NAME_TOKEN}(?:[ \t]+{NAME_TOKEN}){{1,3}})(?=[ \t]*(?:[,–\-|(•:]|$))", re.M)
# Kişi adını önceden haber veren sözcükler ("... arkadaşım Ayşe Kaya ile"). Bilinçli olarak KISA tutuldu.
CUE_RE = re.compile(
    rf"(?<![\wçğıöşüÇĞİÖŞÜ])(?i:arkadaşım|arkadaşımız|yöneticim|müdürüm|amirim|mentorum|danışmanım|my\s+manager|colleague)"
    rf"[ \t]+({NAME_TOKEN}(?:[ \t]+{NAME_TOKEN}){{1,2}})")
PHOTO_MARK_RE = re.compile(r"\[(?:Foto(?:ğ|g)raf|Photo|FOTO)\]", re.I)


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    label: str
    source: str = ""

    @property
    def category(self) -> str:
        return LABELS[self.label][0]

    @property
    def policy(self) -> str:
        return LABELS[self.label][1]

    @property
    def priority(self) -> int:
        return LABELS[self.label][2]


def _is_name_word(tok: str) -> bool:
    f = fold(tok)
    return f not in ORG_WORDS_FOLDED and f not in SECTION_WORDS_FOLDED


def _line_bounds(text: str, pos: int):
    s = text.rfind("\n", 0, pos) + 1
    e = text.find("\n", pos)
    return s, (len(text) if e == -1 else e)


class Detector:
    def __init__(self, name_strategies: Optional[Iterable[str]] = None):
        self.name_strategies: Set[str] = set(ALL_NAME_STRATEGIES if name_strategies is None else name_strategies)
        self._label_res = {}
        for lab, pats in FIELD_LABELS.items():
            joined = "|".join(pats)
            self._label_res[lab] = re.compile(
                rf"^[ \t]*[-•*]?[ \t]*(?:{joined})[ \t]*[:\-–][ \t]*[^\n]*", re.I | re.M)
        self._free_res = {lab: [re.compile(p, re.I) for p in pats] for lab, pats in FREE_TEXT_PROXY.items()}

    # ------------------------------------------------------------------ kimlik / iletişim
    def _contact_spans(self, text: str) -> List[Span]:
        out: List[Span] = []
        for m in EMAIL_RE.finditer(text):
            out.append(Span(m.start(), m.end(), "EPOSTA", "regex"))
        for m in EMAIL_OBF_RE.finditer(text):
            out.append(Span(m.start(), m.end(), "EPOSTA", "regex-obf"))
        for m in URL_RE.finditer(text):
            out.append(Span(m.start(), m.end(), "URL_PROFIL", "regex"))
        for m in IBAN_RE.finditer(text):
            if V.valid_iban_tr(m.group()):
                out.append(Span(m.start(), m.end(), "IBAN", "regex+mod97"))
        for m in TCKN_LABELED_RE.finditer(text):
            out.append(Span(m.start(1), m.end(1), "TC_KIMLIK", "etiketli"))
        for m in TCKN_RE.finditer(text):
            if V.valid_tckn(m.group()):
                out.append(Span(m.start(), m.end(), "TC_KIMLIK", "regex+sağlama"))
        for m in PHONE_RE.finditer(text):
            if V.valid_phone_tr(m.group()):
                s, e = m.start(), m.end()
                raw = m.group()
                # baştaki/sondaki ayraçları kes
                s += len(raw) - len(raw.lstrip(" \t-."))
                e -= len(raw) - len(raw.rstrip(" \t-."))
                out.append(Span(s, e, "TELEFON", "regex"))
        for m in PHONE_SPACED_RE.finditer(text):
            if V.valid_phone_tr(m.group()):
                out.append(Span(m.start(), m.end(), "TELEFON", "regex-spaced"))
        return out

    # ------------------------------------------------------------------ adres
    def _address_spans(self, text: str) -> List[Span]:
        out: List[Span] = []
        for m in ADDR_LABEL_RE.finditer(text):
            s, e = m.start(1), m.end(1)
            out.append(Span(s, e, "ADRES", "etiketli"))
        for m in ADDR_KEYWORD_RE.finditer(text):
            ls, le = _line_bounds(text, m.start())
            line = text[ls:le]
            # satırda adres sayısı (kapı no / daire) yoksa adres sayma
            seg_start = m.start()
            # sola doğru en çok 3 Büyük harfli sözcük (mahalle/cadde adı) ekle
            left = text[ls:seg_start]
            toks = list(re.finditer(rf"{NAME_TOKEN}", left))
            take = 0
            for t in reversed(toks):
                if left[t.end():].strip(" \t") == "" or take > 0:
                    take += 1
                    seg_start = ls + t.start()
                    if take >= 3:
                        break
                else:
                    break
            # sağa doğru ayraçlara kadar
            rest = text[m.end():le]
            cut = re.search(r"[|•;]|\bTel\b|\bE-?posta\b|\bGSM\b|\+90", rest)
            seg_end = m.end() + (cut.start() if cut else len(rest))
            seg = text[seg_start:seg_end].rstrip(" \t,.-")
            if re.search(r"\b(?:No|Kapı|Daire|D|Kat)\s*[:.]?\s*\d+|\d+\s*/\s*\d+|\b\d{1,4}\b", seg):
                out.append(Span(seg_start, seg_start + len(seg), "ADRES", "anahtar-sözcük"))
        return out

    # ------------------------------------------------------------------ ad soyad
    def _name_spans(self, text: str) -> List[Span]:
        st = self.name_strategies
        out: List[Span] = []
        if "labeled" in st:
            for m in NAME_LABEL_RE.finditer(text):
                out.append(Span(m.start(1), m.end(1), "AD_SOYAD", "etiketli"))
        if "title" in st:
            for m in TITLE_RE.finditer(text):
                toks = [t for t in re.findall(NAME_TOKEN, m.group(1)) if _is_name_word(t)]
                if toks:
                    out.append(Span(m.start(1), m.start(1) + len(m.group(1).rstrip()), "AD_SOYAD", "unvan"))
        if "signature" in st:
            for m in SIGNATURE_RE.finditer(text):
                out.append(Span(m.start(1), m.end(1), "AD_SOYAD", "imza"))
        if "header" in st:
            offset = 0
            seen = 0
            for line in text.split("\n"):
                stripped = line.strip()
                if stripped:
                    seen += 1
                    if seen > 4:
                        break
                    seg = re.split(r"\s*[|•–—]\s*|\s+-\s+|,\s*", stripped)[0].strip()
                    toks = TOKEN_RE.findall(seg)
                    if (2 <= len(toks) <= 4 and re.fullmatch(rf"(?:{NAME_TOKEN})(?:[ \t]+{NAME_TOKEN})*", seg)
                            and all(_is_name_word(t) for t in toks)):
                        s = offset + line.index(seg)
                        out.append(Span(s, s + len(seg), "AD_SOYAD", "başlık-satırı"))
                        break
                offset += len(line) + 1
        if "reference" in st:
            for hm in REF_HEADING_RE.finditer(text):
                block_end = hm.end()
                for _ in range(6):
                    nl = text.find("\n", block_end + 1)
                    block_end = len(text) if nl == -1 else nl
                    if nl == -1:
                        break
                block = text[hm.end():block_end]
                for m in REF_LINE_RE.finditer(block):
                    toks = TOKEN_RE.findall(m.group(1))
                    if all(_is_name_word(t) for t in toks):
                        s = hm.end() + m.start(1)
                        out.append(Span(s, s + len(m.group(1)), "AD_SOYAD", "referans"))
        if "cue" in st:
            for m in CUE_RE.finditer(text):
                toks = TOKEN_RE.findall(m.group(1))
                if all(_is_name_word(t) for t in toks):
                    out.append(Span(m.start(1), m.end(1), "AD_SOYAD", "ipucu-sözcük"))
        if "gazetteer" in st:
            for m in NAME_SEQ_RE.finditer(text):
                toks = list(TOKEN_RE.finditer(m.group()))
                i = 0
                while i < len(toks) - 1:
                    if fold(toks[i].group()) in FIRST_NAMES_FOLDED:
                        j = i + 1
                        # ikinci ad (örn. Ayşe Nur Kaya) ve soyad
                        while j < len(toks) - 1 and fold(toks[j].group()) in FIRST_NAMES_FOLDED and j - i < 2:
                            j += 1
                        if _is_name_word(toks[j].group()) and j - i <= 2:
                            nxt = toks[j + 1].group() if j + 1 < len(toks) else ""
                            prev = toks[i - 1].group() if i > 0 else ""
                            if fold(nxt) in ORG_WORDS_FOLDED or fold(prev) in ORG_WORDS_FOLDED:
                                i = j + 1
                                continue
                            s = m.start() + toks[i].start()
                            e = m.start() + toks[j].end()
                            out.append(Span(s, e, "AD_SOYAD", "sözlük"))
                            i = j + 1
                            continue
                    i += 1
        return out

    # ------------------------------------------------------------------ dolaylı hassas / özel nitelikli
    def _proxy_spans(self, text: str) -> List[Span]:
        out: List[Span] = []
        for lab, rx in self._label_res.items():
            for m in rx.finditer(text):
                s = m.start() + (len(m.group()) - len(m.group().lstrip(" \t-•*")))
                out.append(Span(s, m.end(), lab, "etiketli-alan"))
        for m in PHOTO_MARK_RE.finditer(text):
            out.append(Span(m.start(), m.end(), "FOTOGRAF", "işaret"))
        for lab, rxs in self._free_res.items():
            for rx in rxs:
                for m in rx.finditer(text):
                    out.append(Span(m.start(), m.end(), lab, "serbest-metin"))
        return out

    # ------------------------------------------------------------------ birleştirme
    def detect(self, text: str) -> List[Span]:
        cands = (self._contact_spans(text) + self._address_spans(text) + self._name_spans(text)
                 + self._proxy_spans(text))
        cands = [c for c in cands if c.end > c.start]
        cands.sort(key=lambda s: (-s.priority, -(s.end - s.start), s.start))
        accepted: List[Span] = []
        for c in cands:
            if all(c.end <= a.start or c.start >= a.end for a in accepted):
                accepted.append(c)
        accepted.sort(key=lambda s: s.start)
        return accepted
