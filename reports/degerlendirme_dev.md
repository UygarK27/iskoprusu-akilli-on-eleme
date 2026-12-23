# PII Guard ölçümü – cv_dev.jsonl

## Tam dedektör (tüm ad stratejileri)

- Belge sayısı: **300**
- Mikro ortalama: precision **1.000**, recall **1.000**, F1 **1.000**
- Doğrudan tanımlayıcılarda harf-rakam ağırlıklı **sızıntı oranı: 0.000%**
- 100 belgede yanlış pozitif: 0.0
- Kapı kararı dağılımı: {'ALLOW_WITH_REVIEW': 282, 'ALLOW': 18}

| Tür | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| ADRES | 217 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| AD_SOYAD | 510 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| ASKERLIK | 110 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| CINSIYET | 71 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DERNEK_SENDIKA | 9 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DIN | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DOGUM_TARIHI | 140 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EPOSTA | 300 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| FOTOGRAF | 82 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IBAN | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| KAN_GRUBU | 16 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| MEDENI_DURUM | 159 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| SAGLIK_ENGEL | 11 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TC_KIMLIK | 9 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TELEFON | 390 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| URL_PROFIL | 78 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UYRUK | 83 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| YAS | 74 | 0 | 0 | 1.000 | 1.000 | 1.000 |

Kolay / zor recall: {'easy': 1.0, 'hard': 1.0}

Ad-soyad recall'u (ad kökenine göre; gruplar yalnızca ölçüm amaçlı, yaklaşıktır):

| Köken | n | Recall |
|---|---:|---:|
| arapca | 47 | 1.000 |
| ermenice | 30 | 1.000 |
| kurtce | 61 | 1.000 |
| rumca | 25 | 1.000 |
| turkce | 291 | 1.000 |
| yabanci | 56 | 1.000 |

## Taban çizgisi: yalnızca ad sözlüğü

- Belge sayısı: **300**
- Mikro ortalama: precision **1.000**, recall **0.861**, F1 **0.925**
- Doğrudan tanımlayıcılarda harf-rakam ağırlıklı **sızıntı oranı: 14.180%**
- 100 belgede yanlış pozitif: 0.0
- Kapı kararı dağılımı: {'ALLOW_WITH_REVIEW': 282, 'ALLOW': 18}

| Tür | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| ADRES | 217 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| AD_SOYAD | 196 | 0 | 314 | 1.000 | 0.384 | 0.555 |
| ASKERLIK | 110 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| CINSIYET | 71 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DERNEK_SENDIKA | 9 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DIN | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DOGUM_TARIHI | 140 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EPOSTA | 300 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| FOTOGRAF | 82 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IBAN | 3 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| KAN_GRUBU | 16 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| MEDENI_DURUM | 159 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| SAGLIK_ENGEL | 11 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TC_KIMLIK | 9 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TELEFON | 390 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| URL_PROFIL | 78 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UYRUK | 83 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| YAS | 74 | 0 | 0 | 1.000 | 1.000 | 1.000 |

Kolay / zor recall: {'easy': 0.8515, 'hard': 0.9645}

Ad-soyad recall'u (ad kökenine göre; gruplar yalnızca ölçüm amaçlı, yaklaşıktır):

| Köken | n | Recall |
|---|---:|---:|
| arapca | 47 | 0.000 |
| ermenice | 30 | 0.000 |
| kurtce | 61 | 0.000 |
| rumca | 25 | 0.000 |
| turkce | 291 | 0.673 |
| yabanci | 56 | 0.000 |
