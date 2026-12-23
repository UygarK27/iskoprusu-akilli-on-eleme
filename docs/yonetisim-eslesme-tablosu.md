# Yönerge ↔ teslim eşleşme tablosu

Yönergedeki her şartın nerede karşılandığını gösterir. Jüri veya kendi kontrolünüz için.

## Yönetişim Dosyası (10–15 sayfa gövde)

| Yönerge şartı | Nerede |
|---|---|
| Kapak: grup no (yok), üye, vaka, iz | `yonetisim-dosyasi.pdf` s. 1 (`meta.json` ile doldurulur) |
| Bölüm 1 — problem, kullanıcılar, risk sınıfı (H1, H12) | Bölüm 1 (1.1–1.5), AI Act yüksek risk gerekçesi, taslak üründeki sorunlar |
| Bölüm 2 — veri envanteri ve mimari kararı (H2) | Bölüm 2: envanter tablosu, lakehouse + MDM, seçilmeyenler; ADR-0001 |
| Bölüm 3 — kalite planı: ilk 3 boyut, ≥ 5 metrik (eşik/eylem/sahip), kaynak–akış | Bölüm 3: 3 boyut, 9 metrik (M1–M9), kaynak–akış tablosu |
| Bölüm 4 — üstveri: ≥ 5 terim (tanım–sahip–bağlı veri), 8 alanlı sözleşme, uçtan uca soyağacı | Bölüm 4: 10 terim, 8 alanlı sözleşme (+ `contracts/*.yaml`), Ek-A Diyagram 3 |
| Bölüm 5 — roller + ≥ 6 faaliyetli RACI, tek A, çatışmalar | Bölüm 5: 9 rol, 11 faaliyet, 7 çatışma |
| Bölüm 6 — gizlilik/güvenlik/KVKK: kişisel–özel nitelikli, maskeleme/takma ad/anonim, RBAC/ABAC, hukuki dayanak, aydınlatma soruları | Bölüm 6: 6.1–6.7; çalışan bileşen kanıtı |
| Bölüm 7 — eğitim verisi, etiket, yanlılık: etiket hataları, temsil, vekiller, adillik metriği | Bölüm 7: 7.1–7.6, simülasyon tablosu |
| Bölüm 8 — 1 sayfalık model kartı, açıklama düzeyleri, izleme (drift + olay) | Bölüm 8: 8.1 model kartı, 8.2 düzeyler, 8.3 izleme (PSI 0,10/0,25), 8.4 5 adım olay planı |
| Her bölüm sonunda "Varsayımlarımız" | 8 bölümün hepsinde; ek olarak "Yapmayacaklarımız ve nedeni" |
| Diyagramlar/ekler sayfa sınırına dâhil değil | Ek-A (3 diyagram), Ek-B kaynakça |
| Kaynak gösterimi | Ek-B kaynakça; metin içinde madde numaraları |

## İz B — Mimari + çalışan bileşen (30 puan)

| Yönerge şartı | Nerede |
|---|---|
| Mermaid ≥ 3 diyagram: C4 L1, C4 L2, veri akışı + soyağacı | `docs/architecture/01-context.mmd`, `02-container.mmd`, `03-dataflow-lineage.mmd` (+ SVG/PNG, `diagrams.md`) |
| ≥ 4 ADR (bağlam / karar / alternatifler / sonuçlar, yönetişim etkisi) | `docs/adr/0001…0005` (5 adet) |
| Çalışan yönetişim bileşeni, sentetik veri, README'de çalıştırma | `pii_guard/`, `tools/`, `data/synthetic/`, `README.md` |
| ≤ 2 sayfa mimari gerekçe | `docs/mimari-gerekce.md` |
| Tek Git deposu | Bu depo (GitHub; bağlantı `yonetisim-dosyasi/meta.json` ve README'de) |
| Her üyenin ≥ 1 anlamlı commit'i (tek üye: Uygar Keçeli) | `git log` · `docs/ekip-gorev-dagilimi.md` |

## Diğer teslimler ve kurallar

| Şart | Nerede |
|---|---|
| Yapay Zeka Kullanım Günlüğü (≥ 12 kayıt, ≥ 3 hata kaydı) | `docs/ai-kullanim-gunlugu.md` (16 kayıt + 13 hata kaydı; kendi satırlarınızı eklemelisiniz) |
| Sunum materyali (canlı anlatım yok; slaytlar + gönüllü ile demo) | `sunum/sunum.pptx` (9 slayt, notlarla) · `docs/sunum-akisi.md` · `calistir.py` |
| Akran değerlendirmesi | **Sizin işiniz** (LMS) |
| Gerçek kişi verisi yok; sentetik üretim açıklanır | `data/synthetic/README.md` |
| Gizli işveren materyali yok | Yok; tüm içerik kurgusal vakadan türetildi |
| Her satır açıklanabilir olmalı | Satır satır okuyun; `docs/ai-kullanim-gunlugu.md` başlığı |
| "Yapmayacaklarımız" | Her bölümün sonunda |
