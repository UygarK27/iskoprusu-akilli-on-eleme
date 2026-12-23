"""Adillik simülasyonu (SENTETİK; mekanizmayı göstermek için, gerçek dünya ölçümü DEĞİLDİR).

Soru: "Geçmiş tıklama etiketleriyle eğitilmiş bir sıralayıcı, cinsiyet/yaş sütunu OLMASA bile
      işverenin geçmiş yanlılığını yeniden üretir mi? Ölçüt tabanlı skor (ADR-0002) bunu azaltır mı?"

Kurgu (hepsi bilerek, açıkça kurulmuş varsayımlardır):
  * Gizli beceri düzeyi (skill) her cinsiyet ve yaş grubunda AYNI dağılımdan gelir (grup farkı yoktur).
  * Gözlenen CV alanları: ilana uygunluk (skill + gürültü), askerlik beyanı (erkekler için vekil),
    mezuniyet yılı bandı (yaş için vekil), kariyer boşluğu (kadınlarda ortalama daha yüksek),
    okul kademesi (becerinin yalnızca zayıf göstergesi).
  * Geçmiş tıklamalar (etiket): işveren davranışı = beceri + YANLILIK (kadınlara, 45+ yaşa karşı).
  * Model A (naif): geçmiş tıklamalardan lojistik regresyon; cinsiyet/yaş sütunu YOK ("körlük adalet değildir").
  * Model B (ölçüt tabanlı): yalnızca ilana uygunluk (zorunlu/tercih edilen nitelik kapsaması).
  * Her ilanda ilk 50 aday gösterilir (1000 başvuru / ilan).

Çıktı: gruba göre ilk-50'ye girme oranı, dengesiz etki oranı (disparate impact, 4/5 kuralı eşiği 0,80),
       fırsat eşitliği farkı (gerçekten nitelikli adaylarda seçilme oranı farkı), kesişimsel gruplar,
       ve geri besleme döngüsü (tıklamaların yalnızca gösterilen adaylardan gelmesi) turları.

Kullanım:  python tools/fairness_demo.py [--seed 2026] [--out reports/adillik_simulasyonu]
"""

import argparse
import json
from pathlib import Path

import numpy as np

N_POSTINGS = 40
APPLICANTS = 1000
TOP_K = 50
QUALIFIED_Z = 1.0  # gerçek beceri z>1 -> "gerçekten nitelikli" (yaklaşık %16)
BIAS_FEMALE = -0.7
BIAS_AGE45 = -0.9
TIER1_BONUS = 0.4
EXPOSURE_BELOW_TOP = 0.05  # listede görünmeyen adayın tıklanma olasılığı çarpanı (daha düşük uygunluk etiketi)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def make_pool(rng, n_postings=N_POSTINGS, per=APPLICANTS):
    n = n_postings * per
    female = rng.random(n) < 0.5
    age = rng.choice([0, 1, 2], size=n, p=[0.45, 0.35, 0.20])  # 0: <35, 1: 35-44, 2: 45+
    skill = rng.normal(0, 1, n)                                 # gruplar arası fark YOK
    fit = skill + rng.normal(0, 0.5, n)                         # ilana uygunluk (ölçüt kapsaması)
    military_declared = ((~female) & (rng.random(n) < 0.85)).astype(float)
    grad_band = np.clip(age + (rng.random(n) < 0.08) * rng.choice([-1, 1], n), 0, 2)  # yaş vekili
    gap_months = np.maximum(0, rng.normal(np.where(female, 9, 3), 6))
    school_tier = np.clip(np.round(2 + 0.4 * skill + rng.normal(0, 1, n)), 1, 3)
    posting = np.repeat(np.arange(n_postings), per)
    return dict(female=female, age=age, skill=skill, fit=fit, military=military_declared, grad=grad_band,
                gap=gap_months, tier=school_tier, posting=posting)


def features(d):
    X = np.column_stack([
        d["fit"], d["military"], (d["grad"] == 1).astype(float), (d["grad"] == 2).astype(float),
        d["gap"] / 12.0, (d["tier"] == 1).astype(float), (d["tier"] == 3).astype(float)])
    return X


FEATURE_NAMES = ["ilana_uygunluk", "askerlik_beyani", "mezuniyet_35-44", "mezuniyet_45+",
                 "kariyer_boslugu_yil", "okul_kademe1", "okul_kademe3"]


def employer_click_prob(d):
    logit = (1.0 * d["skill"] + BIAS_FEMALE * d["female"] + BIAS_AGE45 * (d["age"] == 2)
             + TIER1_BONUS * (d["tier"] == 1) - 1.2)
    return sigmoid(logit)


def fit_logreg(X, y, l2=1e-3, iters=30, sample_weight=None):
    Xb = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(Xb.shape[1])
    sw = np.ones(len(y)) if sample_weight is None else sample_weight
    for _ in range(iters):  # IRLS (Newton)
        p = sigmoid(Xb @ w)
        W = sw * p * (1 - p) + 1e-9
        g = Xb.T @ (sw * (y - p)) - l2 * w
        H = (Xb.T * W) @ Xb + l2 * np.eye(len(w))
        w = w + np.linalg.solve(H, g)
    return w


def score_logreg(w, X):
    return np.column_stack([np.ones(len(X)), X]) @ w


def top_k_mask(score, posting, k=TOP_K):
    sel = np.zeros(len(score), dtype=bool)
    for p in np.unique(posting):
        idx = np.where(posting == p)[0]
        sel[idx[np.argsort(-score[idx])[:k]]] = True
    return sel


def group_stats(d, sel):
    def rate(mask):
        return float(sel[mask].mean()) if mask.sum() else float("nan")
    qual = d["skill"] > QUALIFIED_Z
    out = {}
    groups = {"kadin": d["female"], "erkek": ~d["female"], "yas_<35": d["age"] == 0, "yas_35-44": d["age"] == 1,
              "yas_45+": d["age"] == 2}
    for name, m in groups.items():
        out[name] = {"n": int(m.sum()), "secilme_orani": round(rate(m), 4),
                     "nitelikli_secilme_orani(TPR)": round(rate(m & qual), 4)}
    di_gender = out["kadin"]["secilme_orani"] / out["erkek"]["secilme_orani"]
    rates_age = [out[g]["secilme_orani"] for g in ("yas_<35", "yas_35-44", "yas_45+")]
    di_age = min(rates_age) / max(rates_age)
    eo_gender = out["kadin"]["nitelikli_secilme_orani(TPR)"] - out["erkek"]["nitelikli_secilme_orani(TPR)"]
    tpr_age = [out[g]["nitelikli_secilme_orani(TPR)"] for g in ("yas_<35", "yas_35-44", "yas_45+")]
    inter = {}
    for g_name, gm in (("kadin", d["female"]), ("erkek", ~d["female"])):
        for a_name, am in (("<35", d["age"] == 0), ("45+", d["age"] == 2)):
            m = gm & am
            inter[f"{g_name}_{a_name}"] = {"n": int(m.sum()), "secilme_orani": round(rate(m), 4)}
    best = max(v["secilme_orani"] for v in inter.values())
    worst = min(v["secilme_orani"] for v in inter.values())
    return {
        "gruplar": out,
        "dengesiz_etki_cinsiyet(kadin/erkek)": round(di_gender, 3),
        "dengesiz_etki_yas(min/max)": round(di_age, 3),
        "firsat_esitligi_farki_cinsiyet(kadin-erkek, TPR)": round(eo_gender, 3),
        "firsat_esitligi_farki_yas(max-min, TPR)": round(max(tpr_age) - min(tpr_age), 3),
        "kesisimsel": inter,
        "kesisimsel_min/max": round(worst / best, 3),
    }


def feedback_rounds(rng, rounds=4):
    """Geri besleme döngüsü: yalnızca gösterilen adaylar (ilk 50) tam olasılıkla tıklanır; modeli bu
    tıklamalarla yeniden eğit. Not: kaba bir model; amaç yönü göstermek, büyüklüğü iddia etmek değil."""
    d = make_pool(rng)
    base_p = employer_click_prob(d)
    y0 = (rng.random(len(base_p)) < base_p).astype(float)
    X = features(d)
    w = fit_logreg(X, y0)
    history = []
    for r in range(rounds + 1):
        s = score_logreg(w, X)
        sel = top_k_mask(s, d["posting"])
        st = group_stats(d, sel)
        history.append({"tur": r, "di_cinsiyet": st["dengesiz_etki_cinsiyet(kadin/erkek)"], "di_yas": st["dengesiz_etki_yas(min/max)"],
                        "kesisimsel_min/max": st["kesisimsel_min/max"]})
        # yeni tıklamalar: gösterilmeyenlerin görünürlüğü çok düşük
        exposure = np.where(sel, 1.0, EXPOSURE_BELOW_TOP)
        y = (rng.random(len(base_p)) < base_p * exposure).astype(float)
        w = fit_logreg(X, y)
    return history


def run(seed):
    rng = np.random.default_rng(seed)
    train, test = make_pool(rng), make_pool(rng)
    ptrain = employer_click_prob(train)
    ytrain = (rng.random(len(ptrain)) < ptrain).astype(float)
    w = fit_logreg(features(train), ytrain)
    s_naive = score_logreg(w, features(test))
    s_criteria = test["fit"]
    s_oracle = test["skill"]  # erişilemez referans: gerçek beceriyle sıralama
    results = {
        "ayarlar": {"seed": seed, "ilan": N_POSTINGS, "basvuru_ilan": APPLICANTS, "top_k": TOP_K,
                    "yanlilik_kadin_logit": BIAS_FEMALE, "yanlilik_45plus_logit": BIAS_AGE45,
                    "NOT": "Sentetik; gruplar arası gerçek beceri farkı YOK; fark = işveren yanlılığı + vekil değişkenler."},
        "model_katsayilari_naif": {n: round(float(v), 3) for n, v in zip(["sabit"] + FEATURE_NAMES, w)},
        "A_naif_tiklama_modeli": group_stats(test, top_k_mask(s_naive, test["posting"])),
        "B_olcut_tabanli_skor": group_stats(test, top_k_mask(s_criteria, test["posting"])),
        "referans_gercek_beceri": group_stats(test, top_k_mask(s_oracle, test["posting"])),
        "geri_besleme_turlari_naif": feedback_rounds(np.random.default_rng(seed + 1)),
    }
    return results


def to_markdown(r):
    def row(name, st):
        return (f"| {name} | {st['gruplar']['kadin']['secilme_orani']:.3f} | {st['gruplar']['erkek']['secilme_orani']:.3f} | "
                f"{st['dengesiz_etki_cinsiyet(kadin/erkek)']:.2f} | {st['gruplar']['yas_45+']['secilme_orani']:.3f} | "
                f"{st['gruplar']['yas_<35']['secilme_orani']:.3f} | {st['dengesiz_etki_yas(min/max)']:.2f} | "
                f"{st['firsat_esitligi_farki_cinsiyet(kadin-erkek, TPR)']:+.3f} | {st['kesisimsel_min/max']:.2f} |")
    L = ["# Adillik simülasyonu (SENTETİK)", "",
         "> Bu bir **mekanizma gösterimidir**, gerçek dünya ölçümü değildir. Gruplar arasında gerçek beceri farkı **yoktur**; "
         "gözlenen farklar yalnızca (1) bilerek enjekte edilen geçmiş işveren yanlılığından ve (2) vekil değişkenlerden gelir.", "",
         f"Ayarlar: {r['ayarlar']}", "",
         "| Sıralayıcı | Kadın ilk-50 oranı | Erkek | DI (K/E) | 45+ | <35 | DI (yaş min/max) | Fırsat eşitliği farkı (K−E, TPR) | Kesişimsel min/max |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
         row("A · naif (geçmiş tıklamalar, cinsiyet/yaş sütunu yok)", r["A_naif_tiklama_modeli"]),
         row("B · ölçüt tabanlı (yalnızca ilana uygunluk)", r["B_olcut_tabanli_skor"]),
         row("Referans · gerçek beceri (gözlenemez)", r["referans_gercek_beceri"]), "",
         "DI = dengesiz etki oranı (4/5 kuralı alarm eşiği 0,80). TPR: gerçekten nitelikli (beceri z>1) adaylarda seçilme oranı.", "",
         "Naif modelin katsayıları (cinsiyet/yaş yok ama vekiller var): " + ", ".join(f"{k}={v}" for k, v in r["model_katsayilari_naif"].items()), "",
         "## Geri besleme döngüsü (A modeli; yeniden eğitim yalnızca gösterilen adayların tıklamalarıyla)", "",
         "| Tur | DI cinsiyet | DI yaş | Kesişimsel min/max |", "|---:|---:|---:|---:|"]
    for h in r["geri_besleme_turlari_naif"]:
        L.append(f"| {h['tur']} | {h['di_cinsiyet']:.2f} | {h['di_yas']:.2f} | {h['kesisimsel_min/max']:.2f} |")
    L += ["", "Yorum için Yönetişim Dosyası Bölüm 7'ye bakınız. Tek tohum (seed) ile üretilmiştir; "
          "büyüklükler tahmindir, **yön** ve **mekanizma** önemlidir."]
    return "\n".join(L)


if __name__ == "__main__":
    import sys
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = run(a.seed)
    md = to_markdown(res)
    print(md)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out + ".md").write_text(md, encoding="utf-8")
        Path(a.out + ".json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nYazıldı: {a.out}.md / {a.out}.json")
