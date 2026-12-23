"""Maskeleme / kaldırma uygulayıcısı ve "LLM'e gönderilebilir mi?" kapısı (gate).

Karar kuralı (bkz. docs/adr/0003 ve Yönetişim Dosyası Bölüm 6):
  ALLOW              -> bulunan kişisel veri maskelendi, özel nitelikli içerik yok
  ALLOW_WITH_REVIEW  -> özel nitelikli / dolaylı hassas içerik bulundu ve KALDIRILDI;
                        olay günlüğe yazılır, Gözetmen kuyruğuna bildirilir
  BLOCK              -> temizlemeden sonra hâlâ doğrulanabilir bir kimlik/iletişim verisi
                        kaldı; metin bulut LLM'e GÖNDERİLMEZ
"""

import hashlib
import hmac
import os
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .detector import Detector, Span

DROP_MARK = "[KALDIRILDI]"
# Kalıntı denetimi yalnızca yüksek güvenli türlerle yapılır
_RESIDUAL_LABELS = {"EPOSTA", "TELEFON", "TC_KIMLIK", "IBAN"}


@dataclass
class Finding:
    """Günlüğe yazılabilir bulgu: ham değer İÇERMEZ (yalnızca tür ve konum)."""
    label: str
    category: str
    policy: str
    start: int
    end: int
    source: str


@dataclass
class SanitizeResult:
    text: str
    findings: List[Finding]
    gate: str
    counts: Dict[str, int] = field(default_factory=dict)
    category_counts: Dict[str, int] = field(default_factory=dict)

    def audit_record(self) -> dict:
        """Ham metin içermeyen, denetim kaydına yazılabilir özet."""
        return {"gate": self.gate, "counts": self.counts, "category_counts": self.category_counts}


def _pseudonym(label: str, value: str, key: bytes) -> str:
    digest = hmac.new(key, f"{label}|{value}".encode("utf-8"), hashlib.sha256).hexdigest()[:8]
    return f"[{label}_{digest}]"


class Sanitizer:
    def __init__(self, detector: Optional[Detector] = None, mode: str = "placeholder",
                 key: Optional[bytes] = None):
        if mode not in ("placeholder", "pseudonym"):
            raise ValueError("mode 'placeholder' veya 'pseudonym' olmalı")
        self.detector = detector or Detector()
        self.mode = mode
        # Gerçek kullanımda anahtar bir gizli yönetim servisinden gelir; kod içinde SAKLANMAZ.
        self.key = key or os.environ.get("PII_GUARD_KEY", "demo-anahtar-sadece-test").encode("utf-8")

    def sanitize(self, text: str) -> SanitizeResult:
        spans = self.detector.detect(text)
        out, last = [], 0
        for sp in spans:
            out.append(text[last:sp.start])
            if sp.policy == "drop":
                out.append(DROP_MARK)
            elif self.mode == "pseudonym":
                out.append(_pseudonym(sp.label, text[sp.start:sp.end], self.key))
            else:
                out.append(f"[{sp.label}]")
            last = sp.end
        out.append(text[last:])
        clean = "".join(out)

        findings = [Finding(s.label, s.category, s.policy, s.start, s.end, s.source) for s in spans]
        counts = dict(Counter(f.label for f in findings))
        cat_counts = dict(Counter(f.category for f in findings))
        return SanitizeResult(clean, findings, self._gate(clean, cat_counts), counts, cat_counts)

    def _gate(self, clean_text: str, cat_counts: Dict[str, int]) -> str:
        residual = [s for s in self.detector.detect(clean_text) if s.label in _RESIDUAL_LABELS]
        if residual:
            return "BLOCK"
        if cat_counts.get("ozel_nitelikli") or cat_counts.get("dolayli_hassas"):
            return "ALLOW_WITH_REVIEW"
        return "ALLOW"
