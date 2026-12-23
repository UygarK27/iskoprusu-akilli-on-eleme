# PII Guard ölçümü – cv_test.jsonl

## Tam dedektör (tüm ad stratejileri)

- Belge sayısı: **600**
- Mikro ortalama: precision **1.000**, recall **0.998**, F1 **0.999**
- Doğrudan tanımlayıcılarda karakter-ağırlıklı **sızıntı oranı: 0.440%**
- 100 belgede yanlış pozitif: 0.0
- Kapı kararı dağılımı: {'ALLOW_WITH_REVIEW': 563, 'ALLOW': 37}

| Tür | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| ADRES | 402 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| AD_SOYAD | 989 | 0 | 9 | 1.000 | 0.991 | 0.996 |
| ASKERLIK | 233 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| CINSIYET | 131 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DERNEK_SENDIKA | 25 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DIN | 10 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DOGUM_TARIHI | 281 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EPOSTA | 600 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| FOTOGRAF | 183 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IBAN | 7 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| KAN_GRUBU | 27 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| MEDENI_DURUM | 342 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| SAGLIK_ENGEL | 18 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TC_KIMLIK | 24 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TELEFON | 778 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| URL_PROFIL | 182 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UYRUK | 160 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| YAS | 132 | 0 | 0 | 1.000 | 1.000 | 1.000 |

Kolay / zor recall: {'easy': 1.0, 'hard': 0.9769}

Ad-soyad recall'u (ad kökenine göre; gruplar yalnızca ölçüm amaçlı, yaklaşıktır):

| Köken | n | Recall |
|---|---:|---:|
| arapca | 140 | 0.993 |
| ermenice | 129 | 1.000 |
| kurtce | 146 | 0.993 |
| rumca | 135 | 0.993 |
| turkce | 289 | 0.983 |
| yabanci | 159 | 0.994 |

## Taban çizgisi: yalnızca ad sözlüğü

- Belge sayısı: **600**
- Mikro ortalama: precision **1.000**, recall **0.821**, F1 **0.902**
- Doğrudan tanımlayıcılarda karakter-ağırlıklı **sızıntı oranı: 16.760%**
- 100 belgede yanlış pozitif: 0.0
- Kapı kararı dağılımı: {'ALLOW_WITH_REVIEW': 563, 'ALLOW': 37}

| Tür | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| ADRES | 402 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| AD_SOYAD | 186 | 0 | 812 | 1.000 | 0.186 | 0.314 |
| ASKERLIK | 233 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| CINSIYET | 131 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DERNEK_SENDIKA | 25 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DIN | 10 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DOGUM_TARIHI | 281 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EPOSTA | 600 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| FOTOGRAF | 183 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IBAN | 7 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| KAN_GRUBU | 27 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| MEDENI_DURUM | 342 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| SAGLIK_ENGEL | 18 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TC_KIMLIK | 24 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TELEFON | 778 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| URL_PROFIL | 182 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UYRUK | 160 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| YAS | 132 | 0 | 0 | 1.000 | 1.000 | 1.000 |

Kolay / zor recall: {'easy': 0.8077, 'hard': 0.9614}

Ad-soyad recall'u (ad kökenine göre; gruplar yalnızca ölçüm amaçlı, yaklaşıktır):

| Köken | n | Recall |
|---|---:|---:|
| arapca | 140 | 0.000 |
| ermenice | 129 | 0.000 |
| kurtce | 146 | 0.000 |
| rumca | 135 | 0.000 |
| turkce | 289 | 0.644 |
| yabanci | 159 | 0.000 |
