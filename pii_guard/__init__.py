"""pii_guard: İşKöprüsü Akıllı Ön Eleme için kişisel veri tespiti ve maskeleme katmanı.

Özgeçmiş metni bulut LLM'e gönderilmeden ÖNCE bu katmandan geçer (ADR-0003).
"""

from .detector import Detector, Span, LABELS
from .sanitizer import Sanitizer, SanitizeResult

__all__ = ["Detector", "Span", "LABELS", "Sanitizer", "SanitizeResult"]
__version__ = "0.1.0"
