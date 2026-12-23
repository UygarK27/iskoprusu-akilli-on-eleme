"""Canlı demo için önce/sonra HTML raporu (yalnızca standart kütüphane)."""

import html
from typing import List

from .detector import Span

_COLORS = {"kisisel": "#ffd9a8", "dolayli_hassas": "#ffb3b3", "ozel_nitelikli": "#ff8a8a"}


def highlight_html(text: str, spans: List[Span]) -> str:
    out, last = [], 0
    for sp in spans:
        out.append(html.escape(text[last:sp.start]))
        color = _COLORS.get(sp.category, "#eee")
        out.append(f'<mark style="background:{color}" title="{sp.label} · {sp.category} · {sp.policy}">'
                   f'{html.escape(text[sp.start:sp.end])}<sup>{sp.label}</sup></mark>')
        last = sp.end
    out.append(html.escape(text[last:]))
    return "".join(out)


def build_report(title: str, text: str, spans: List[Span], clean: str, gate: str, counts: dict) -> str:
    gate_color = {"ALLOW": "#2e7d32", "ALLOW_WITH_REVIEW": "#ef6c00", "BLOCK": "#c62828"}.get(gate, "#555")
    rows = "".join(f"<tr><td>{html.escape(k)}</td><td>{v}</td></tr>" for k, v in sorted(counts.items()))
    return f"""<!doctype html><html lang="tr"><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>body{{font:14px/1.5 Segoe UI,Arial,sans-serif;margin:24px;color:#222}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
pre{{white-space:pre-wrap;background:#f6f6f6;border:1px solid #ddd;padding:12px;border-radius:6px}}
.gate{{display:inline-block;padding:4px 12px;border-radius:12px;color:#fff;background:{gate_color};font-weight:600}}
sup{{font-size:9px;color:#444;margin-left:2px}} td,th{{border:1px solid #ccc;padding:2px 8px}} table{{border-collapse:collapse}}
.note{{background:#fff8e1;border:1px solid #ffe082;padding:8px 12px;border-radius:6px}}</style>
<h2>{html.escape(title)}</h2>
<p>Kapı kararı: <span class="gate">{gate}</span> &nbsp; (ALLOW: LLM'e gidebilir · ALLOW_WITH_REVIEW: hassas içerik kaldırıldı, Gözetmen'e bildirildi · BLOCK: LLM'e gönderilmez)</p>
<div class="cols"><div><h3>Girdi (tespit edilenler işaretli)</h3><pre>{highlight_html(text, spans)}</pre></div>
<div><h3>Bulut LLM'e giden metin</h3><pre>{html.escape(clean)}</pre></div></div>
<h3>Bulgu sayıları (ham değer günlüğe yazılmaz)</h3><table><tr><th>Tür</th><th>Adet</th></tr>{rows}</table>
<p class="note">Bu çıktı SENTETİK veriyle üretilmiştir. Kural tabanlı tespit kusursuz değildir; kalıntı risk için
bkz. reports/evaluation.md ve Yönetişim Dosyası Bölüm 6.</p></html>"""
