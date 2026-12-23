"""Ölçüm: etiketli sentetik özgeçmişler üzerinde tespit kalitesi.

Metrikler
  * Tür-duyarlı eşleşme: tahmin ile altın aralığın etiketi aynı ve örtüşme >= %50 (altın uzunluğuna göre)
  * Tür başına precision / recall / F1
  * Sızıntı oranı (harf/rakam ağırlıklı): doğrudan kimlik/iletişim türlerinde (AD_SOYAD, TELEFON, EPOSTA, ADRES,
    TC_KIMLIK, IBAN, URL_PROFIL) hiçbir tahminle (türüne bakmaksızın) örtülmeyen altın karakter payı
  * Kolay / zor ayrımı, ad kökenine göre AD_SOYAD recall'u (eşit korunma sorusu)
  * Çeldirici (distractor) kaynaklı yanlış pozitif sayısı
"""

import json
from collections import Counter, defaultdict
from typing import Dict, Iterable, List

from .detector import Detector, LABELS
from .sanitizer import Sanitizer

DIRECT_LABELS = ["AD_SOYAD", "TELEFON", "EPOSTA", "ADRES", "TC_KIMLIK", "IBAN", "URL_PROFIL"]


def load_jsonl(path: str) -> List[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _overlap(a_s, a_e, b_s, b_e) -> int:
    return max(0, min(a_e, b_e) - max(a_s, b_s))


def _prf(tp: int, fp: int, fn: int) -> Dict[str, float]:
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4)}


def evaluate(docs: Iterable[dict], detector: Detector = None, collect_errors: int = 25) -> dict:
    detector = detector or Detector()
    tp, fp, fn = Counter(), Counter(), Counter()
    diff_tp, diff_fn = Counter(), Counter()
    origin_tp, origin_fn = Counter(), Counter()
    leak_chars = Counter()
    gold_chars = Counter()
    fp_examples: Counter = Counter()
    fn_examples: List[dict] = []
    gate = Counter()
    sanitizer = Sanitizer(detector)
    n_docs = 0

    for doc in docs:
        n_docs += 1
        text = doc["text"]
        pred = detector.detect(text)
        gold = doc["spans"]
        used = set()
        # 1) tür-duyarlı eşleşme (bire bir)
        for g in gold:
            glen = g["end"] - g["start"]
            hit = None
            for i, p in enumerate(pred):
                if i in used or p.label != g["label"]:
                    continue
                if _overlap(g["start"], g["end"], p.start, p.end) >= 0.5 * glen:
                    hit = i
                    break
            if hit is not None:
                used.add(hit)
                tp[g["label"]] += 1
                diff_tp[g.get("difficulty", "easy")] += 1
                if g["label"] == "AD_SOYAD":
                    origin_tp[g.get("origin", "?")] += 1
            else:
                fn[g["label"]] += 1
                diff_fn[g.get("difficulty", "easy")] += 1
                if g["label"] == "AD_SOYAD":
                    origin_fn[g.get("origin", "?")] += 1
                if len(fn_examples) < collect_errors:
                    fn_examples.append({"doc": doc["id"], "label": g["label"], "text": text[g["start"]:g["end"]],
                                        "difficulty": g.get("difficulty", "easy")})
        # 2) yanlış pozitifler: hiçbir altın aralıkla örtüşmeyen veya türü uyuşmayan kullanılmamış tahminler
        for i, p in enumerate(pred):
            if i in used:
                continue
            same = any(g["label"] == p.label and _overlap(g["start"], g["end"], p.start, p.end) > 0 for g in gold)
            if same:
                continue  # sınır uyuşmazlığı: eksik/fazla kısım FN olarak zaten sayıldı
            fp[p.label] += 1
            fp_examples[(p.label, text[p.start:p.end])] += 1
        # 3) sızıntı: doğrudan tanımlayıcı altın karakterlerin kaçı hiçbir tahminle örtülmüyor
        for g in gold:
            if g["label"] not in DIRECT_LABELS:
                continue
            covered = [False] * (g["end"] - g["start"])
            for p in pred:
                for k in range(max(p.start, g["start"]), min(p.end, g["end"])):
                    covered[k - g["start"]] = True
            # yalnızca harf/rakam karakterleri sayılır (boşluk/parantez sızıntısı risk değildir)
            alnum = [ch.isalnum() for ch in text[g["start"]:g["end"]]]
            gold_chars[g["label"]] += sum(alnum)
            leak_chars[g["label"]] += sum(1 for c, a in zip(covered, alnum) if a and not c)
        # 4) kapı kararları
        gate[sanitizer.sanitize(text).gate] += 1

    labels = sorted(set(list(tp) + list(fn) + list(fp)))
    per_label = {lab: _prf(tp[lab], fp[lab], fn[lab]) for lab in labels}
    micro = _prf(sum(tp.values()), sum(fp.values()), sum(fn.values()))
    direct_gold = sum(gold_chars.values())
    direct_leak = sum(leak_chars.values())
    origins = sorted(set(origin_tp) | set(origin_fn))
    return {
        "n_docs": n_docs,
        "micro": micro,
        "per_label": per_label,
        "leak_rate_direct_identifiers": round(direct_leak / direct_gold, 4) if direct_gold else 0.0,
        "leak_rate_by_label": {l: round(leak_chars[l] / gold_chars[l], 4) for l in gold_chars},
        "recall_by_difficulty": {d: round(diff_tp[d] / (diff_tp[d] + diff_fn[d]), 4)
                                 for d in sorted(set(diff_tp) | set(diff_fn))},
        "name_recall_by_origin": {o: {"recall": round(origin_tp[o] / (origin_tp[o] + origin_fn[o]), 4),
                                      "n": origin_tp[o] + origin_fn[o]} for o in origins},
        "false_positives_per_100_docs": round(100 * sum(fp.values()) / max(n_docs, 1), 2),
        "top_false_positives": [{"label": k[0], "text": k[1], "count": c} for k, c in fp_examples.most_common(10)],
        "missed_examples": fn_examples,
        "gate_distribution": dict(gate),
    }


def render_markdown(title: str, results: Dict[str, dict]) -> str:
    """results: {'Tam dedektör': {...}, 'Yalnızca sözlük (taban çizgisi)': {...}}"""
    L = [f"# {title}", ""]
    for name, r in results.items():
        L += [f"## {name}", "",
              f"- Belge sayısı: **{r['n_docs']}**",
              f"- Mikro ortalama: precision **{r['micro']['precision']:.3f}**, recall **{r['micro']['recall']:.3f}**, "
              f"F1 **{r['micro']['f1']:.3f}**",
              f"- Doğrudan tanımlayıcılarda harf-rakam ağırlıklı **sızıntı oranı: {r['leak_rate_direct_identifiers']:.3%}**",
              f"- 100 belgede yanlış pozitif: {r['false_positives_per_100_docs']}",
              f"- Kapı kararı dağılımı: {r['gate_distribution']}",
              "", "| Tür | TP | FP | FN | Precision | Recall | F1 |", "|---|---:|---:|---:|---:|---:|---:|"]
        for lab, m in r["per_label"].items():
            L.append(f"| {lab} | {m['tp']} | {m['fp']} | {m['fn']} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} |")
        L += ["", f"Kolay / zor recall: {r['recall_by_difficulty']}", "",
              "Ad-soyad recall'u (ad kökenine göre; gruplar yalnızca ölçüm amaçlı, yaklaşıktır):", "",
              "| Köken | n | Recall |", "|---|---:|---:|"]
        for o, v in r["name_recall_by_origin"].items():
            L.append(f"| {o} | {v['n']} | {v['recall']:.3f} |")
        if r["top_false_positives"]:
            L += ["", "En sık yanlış pozitifler: " + ", ".join(
                f"`{x['text']}`→{x['label']} (×{x['count']})" for x in r["top_false_positives"][:6])]
        L.append("")
    return "\n".join(L)
