## Sonuç: yayın kapıları, açık riskler ve 90 günlük plan {.unnumbered}

Takvim baskısı (3 ay) kapıların atlanmasına yol açmasın diye yayın kararı, aşağıdaki **kapılara** bağlanır; kapılar yeşil değilse yayın **kayar** — bu, baştan kabul edilmiş bir karardır (RACI satır 3: karar yetkisi Model Sahibi'nde).

| # | Yayın kapısı | Kanıt | Karar sahibi | Bugünkü durum |
|---|---|---|---|---|
| G1 | Hukuki dayanak, aydınlatma metni, LLM sözleşmesi (DPA, sıfır saklama, aktarım), saklama süreleri | Hukuk imzası | HK | **Açık** |
| G2 | PII Guard gerçek örneklemle ölçüldü; M5 kalıntı riski giderildi **veya** yazılı kabul edildi | Ölçüm raporu + imza | RU | Bileşen hazır; sentetik sızıntı %0,29 → hedef (0) **karşılanmıyor** |
| G3 | Gölge modda adillik: DI ≥ 0,80, fırsat eşitliği farkı ≤ 0,05, kesişimsel min/max ≥ 0,80 | Haftalık rapor | RU / MS | Simülasyon hazır; gerçek ölçüm **yok** |
| G4 | Bağımsız altın küme ve kör panel (κ ≥ 0,70) | Panel raporu | MS / RU | **Açık** |
| G5 | Kill switch + nötr sıralamaya geri dönüş **tatbikatı** | Tatbikat kaydı | MS / EM | **Açık** |
| G6 | İlan linter canlı; yasaklı ilan yayımlanamıyor (M9 = 0) | Test kaydı | ÜM | **Açık** |
| G7 | Aday portalı: bilgilendirme, "Neden?", itiraz kuyruğu, AD kapasitesi | Süreç testi | AD | **Açık** |
| G8 | Roller kişi adıyla atandı (VS, MS, RU, AD) ve Risk Komitesi tanımlı | Atama yazısı | Genel Müdür/CTO | **Açık** |
| G9 | Model kartı v1.0 ve soyağacı/katalog güncel | Kart imzası | MS | v0.1 taslak |
| G10 | Pazarlama dili düzeltildi ("tarafsız" iddiası yok) | Metin onayı | ÜM + HK | **Açık** |

**90 günlük plan.** *Hafta 1–4 — temel:* alım + lakehouse + MDM iskeleti, PII Guard'ın üretim sürümü, ilan linter, rol atamaları, hukuki işler (G1, G6, G8). *Hafta 5–8 — gölge mod:* skor kararı etkilemeden çalışır; kalite (M1–M9) ve adillik metrikleri toplanır; kör panel altın kümeyi oluşturur; kill switch tatbikatı (G2–G5). *Hafta 9–11 — pilot:* az sayıda işverenle, insan paneli yan yana; itiraz yolu canlı (G7). *Hafta 12 — go/no-go:* tüm kapılar yeşilse genel yayın; değilse pilotta kalınır.

**Kabul ettiğimiz ve açık kalan riskler.** (1) Kural tabanlı PII tespiti serbest metindeki sözlük dışı adları kaçırabilir (G2 ile yönetilir). (2) Gönüllü beyan seçilim yanlılığı taşır; adillik ölçümü gruplar için geniş belirsizlik içerebilir. (3) Skor kalitesi işveren ilanının kalitesine bağlıdır. (4) Hukuki dayanaklar yayın öncesi Hukuk tarafından teyit edilmelidir (AI Act tarihi birincil kaynakta doğrulandı; KVKK md. 9 aktarım yöntemi ve md. 11/g kapsamı Hukuk'a bırakıldı). (5) Bu dosyadaki tüm sayısal kanıt **sentetiktir**; gerçek dünya performansı gösterilmemiştir.
