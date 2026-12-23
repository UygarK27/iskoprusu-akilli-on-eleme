# Adillik simülasyonu (SENTETİK)

> Bu bir **mekanizma gösterimidir**, gerçek dünya ölçümü değildir. Gruplar arasında gerçek beceri farkı **yoktur**; gözlenen farklar yalnızca (1) bilerek enjekte edilen geçmiş işveren yanlılığından ve (2) vekil değişkenlerden gelir.

Ayarlar: {'seed': 2026, 'ilan': 40, 'basvuru_ilan': 1000, 'top_k': 50, 'yanlilik_kadin_logit': -0.7, 'yanlilik_45plus_logit': -0.9, 'NOT': 'Sentetik; gruplar arası gerçek beceri farkı YOK; fark = işveren yanlılığı + vekil değişkenler.'}

| Sıralayıcı | Kadın ilk-50 oranı | Erkek | DI (K/E) | 45+ | <35 | DI (yaş min/max) | Fırsat eşitliği farkı (K−E, TPR) | Kesişimsel min/max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A · naif (geçmiş tıklamalar, cinsiyet/yaş sütunu yok) | 0.021 | 0.080 | 0.26 | 0.010 | 0.062 | 0.16 | -0.268 | 0.04 |
| B · ölçüt tabanlı (yalnızca ilana uygunluk) | 0.049 | 0.051 | 0.94 | 0.050 | 0.049 | 0.97 | -0.001 | 0.86 |
| Referans · gerçek beceri (gözlenemez) | 0.050 | 0.050 | 1.01 | 0.052 | 0.049 | 0.95 | +0.019 | 0.89 |

DI = dengesiz etki oranı (4/5 kuralı alarm eşiği 0,80). TPR: gerçekten nitelikli (beceri z>1) adaylarda seçilme oranı.

Naif modelin katsayıları (cinsiyet/yaş yok ama vekiller var): sabit=-1.696, ilana_uygunluk=0.749, askerlik_beyani=0.543, mezuniyet_35-44=-0.006, mezuniyet_45+=-0.785, kariyer_boslugu_yil=-0.093, okul_kademe1=0.309, okul_kademe3=0.089

## Geri besleme döngüsü (A modeli; yeniden eğitim yalnızca gösterilen adayların tıklamalarıyla)

| Tur | DI cinsiyet | DI yaş | Kesişimsel min/max |
|---:|---:|---:|---:|
| 0 | 0.31 | 0.15 | 0.02 |
| 1 | 0.26 | 0.18 | 0.02 |
| 2 | 0.25 | 0.18 | 0.02 |
| 3 | 0.26 | 0.20 | 0.02 |
| 4 | 0.25 | 0.22 | 0.02 |

Yorum için Yönetişim Dosyası Bölüm 7'ye bakınız. Tek tohum (seed) ile üretilmiştir; büyüklükler tahmindir, **yön** ve **mekanizma** önemlidir.