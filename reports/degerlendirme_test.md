# PII Guard ölçümü – cv_test.jsonl

## Tam dedektör (tüm ad stratejileri)

- Belge sayısı: **600**
- Mikro ortalama: precision **1.000**, recall **0.997**, F1 **0.999**
- Doğrudan tanımlayıcılarda harf-rakam ağırlıklı **sızıntı oranı: 0.290%**
- 100 belgede yanlış pozitif: 0.0
- Kapı kararı dağılımı: {'ALLOW_WITH_REVIEW': 567, 'ALLOW': 33}

| Tür | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| ADRES | 426 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| AD_SOYAD | 1004 | 0 | 14 | 1.000 | 0.986 | 0.993 |
| ASKERLIK | 250 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| CINSIYET | 143 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DERNEK_SENDIKA | 30 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DIN | 10 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DOGUM_TARIHI | 271 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EPOSTA | 600 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| FOTOGRAF | 188 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IBAN | 7 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| KAN_GRUBU | 18 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| MEDENI_DURUM | 325 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| SAGLIK_ENGEL | 16 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TC_KIMLIK | 24 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TELEFON | 769 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| URL_PROFIL | 194 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UYRUK | 160 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| YAS | 118 | 0 | 0 | 1.000 | 1.000 | 1.000 |

Kolay / zor recall: {'easy': 1.0, 'hard': 0.9639}

Ad-soyad recall'u (ad kökenine göre; gruplar yalnızca ölçüm amaçlı, yaklaşıktır):

| Köken | n | Recall |
|---|---:|---:|
| arapca | 146 | 0.993 |
| ermenice | 145 | 0.986 |
| kurtce | 145 | 0.993 |
| rumca | 136 | 0.993 |
| turkce | 294 | 0.976 |
| yabanci | 152 | 0.987 |

## Taban çizgisi: yalnızca ad sözlüğü

- Belge sayısı: **600**
- Mikro ortalama: precision **1.000**, recall **0.822**, F1 **0.903**
- Doğrudan tanımlayıcılarda harf-rakam ağırlıklı **sızıntı oranı: 18.160%**
- 100 belgede yanlış pozitif: 0.0
- Kapı kararı dağılımı: {'ALLOW_WITH_REVIEW': 567, 'ALLOW': 33}

| Tür | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| ADRES | 426 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| AD_SOYAD | 207 | 0 | 811 | 1.000 | 0.203 | 0.338 |
| ASKERLIK | 250 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| CINSIYET | 143 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DERNEK_SENDIKA | 30 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DIN | 10 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| DOGUM_TARIHI | 271 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| EPOSTA | 600 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| FOTOGRAF | 188 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| IBAN | 7 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| KAN_GRUBU | 18 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| MEDENI_DURUM | 325 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| SAGLIK_ENGEL | 16 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TC_KIMLIK | 24 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| TELEFON | 769 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| URL_PROFIL | 194 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| UYRUK | 160 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| YAS | 118 | 0 | 0 | 1.000 | 1.000 | 1.000 |

Kolay / zor recall: {'easy': 0.8126, 'hard': 0.9278}

Ad-soyad recall'u (ad kökenine göre; gruplar yalnızca ölçüm amaçlı, yaklaşıktır):

| Köken | n | Recall |
|---|---:|---:|
| arapca | 146 | 0.000 |
| ermenice | 145 | 0.000 |
| kurtce | 145 | 0.000 |
| rumca | 136 | 0.000 |
| turkce | 294 | 0.704 |
| yabanci | 152 | 0.000 |
