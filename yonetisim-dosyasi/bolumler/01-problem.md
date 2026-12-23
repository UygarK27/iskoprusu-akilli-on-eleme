## Problem, kullanıcılar ve risk sınıfı

**1.1 Problem ve kapsam.** İşKöprüsü ~4 milyon özgeçmiş ve ~25 bin işverenle çalışan bir işe alım platformudur. "Akıllı Ön Eleme", bir ilana yapılan başvuruları bir *uygunluk skoruyla* sıralar ve her aday için bulut LLM ile 5 cümlelik özet üretir; taslakta ilk 50 aday gösterilir, gerisi "daha düşük uygunluk" olarak etiketlenir. Ürün için süre **3 aydır**. Kapsam dışı: iş ilanı önerisi, aday-aday eşleştirme, işveren kendi verisini ekleme (v1). Bu dosya yalnızca ön eleme sıralamasını ve özetini ele alır.

**1.2 Kullanıcılar ve etkilenenler.**

| Taraf | Rol | Sistemle ilişkisi | Başlıca risk |
|---|---|---|---|
| Aday | Etkilenen kişi (KVKK ilgili kişi) | CV yükler; sıralanır, özetlenir | Haksız dışlanma, ayrımcılık, kişisel verinin buluta gitmesi, itiraz edememe |
| İşveren İK uzmanı | Kullanıcı (AI Act: *deployer*; KVKK: veri sorumlusu — varsayım) | Sıralı listeyi görür, karar verir | Otomasyon yanlılığı ("sistem öyle dedi"), kendi yasal sorumluluğunu bilmemek |
| Risk ve Uyum / KVKK sorumlusu | Denetim | Adillik, gizlilik, olay | Yetkisiz kalması, ürün baskısı |
| Veri Gözetmeni, Platform | Veri yönetişimi, altyapı | Kalite, sözlük, erişim | Kapasite |
| İşKöprüsü (sağlayıcı) | AI Act *provider*; KVKK veri sorumlusu | Sistemi geliştirir, piyasaya sunar | Yüksek riskli sistem yükümlülükleri, itibar |
| Bulut LLM sağlayıcısı | Veri işleyen / GPAI sağlayıcı | Özet üretir | Aktarım, saklama, model değişikliği |

**1.3 Risk sınıfı: yüksek riskli.** AI Act Annex III md. 4(a), işe alımda "başvuruları analiz etmek ve filtrelemek, adayları değerlendirmek/sıralamak" için kullanılan sistemleri yüksek riskli sayar. Sistem gerçek kişileri **profillediği** için Art. 6(3) istisnası da uygulanamaz (profilleme her durumda yüksek risk). Sonuçta aşağıdaki yükümlülükler bize (sağlayıcı) ve işverene (deployer) dağılır:

| Yükümlülük | Madde | Bu dosyada karşılığı |
|---|---|---|
| Risk yönetim sistemi | 9 | Bölüm 1, 8 (olay planı, risk kaydı) |
| Veri ve veri yönetişimi; yanlılık incelemesi | 10 | Bölüm 3, 7 |
| Teknik dokümantasyon; kayıt tutma | 11, 12, Annex IV | Bölüm 4 (soyağacı), Karar Günlüğü, Bölüm 8 |
| Şeffaflık ve kullanım talimatı; insan gözetimi | 13, 14 | Bölüm 5, 8; ADR-0004 |
| Doğruluk, sağlamlık, siber güvenlik | 15 | Bölüm 3, 6, 8 |
| Kalite yönetim sistemi; piyasa sonrası izleme; ciddi olay | 17, 72, 73 | Bölüm 5, 8 |
| Deployer: bilgilendirme ve açıklama hakkı | 26(7), 26(11), 86 | Bölüm 6 (aydınlatma), 8 (açıklama düzeyleri) |

*Tarih notu:* Annex III yükümlülüklerinin uygulanma tarihi "Dijital Omnibus" ile ertelenmiştir: **Regulation (EU) 2026/1744** (8 Temmuz 2026; Official Journal L, 24.7.2026; yayımından üç gün sonra yürürlükte), 2024/1689 sayılı Tüzüğün md. 113'ünü değiştirerek Bölüm III Kısım 1–3 yükümlülüklerinin yüksek riskli **Annex III** sistemleri için **2 Aralık 2027**'de, Annex I sistemleri için 2 Ağustos 2028'de uygulanmasını öngörür (EUR-Lex'teki yayımlanmış metinden Aralık 2026'da doğrulandı). Aynı düzenleme, yanlılık tespiti için özel nitelikli veri işleme istisnasını md. 10(5)'ten çıkarıp yeni **md. 4a**'ya taşımıştır (bkz. Bölüm 6.4). Tasarım tarihten bağımsız olarak şimdi uyumlu yapılmıştır. KVKK yükümlülükleri hâlihazırda geçerlidir.

**1.4 Ürün taslağındaki sorunlu noktalar ve kararımız.**

| Taslakta | Sorun | Kararımız |
|---|---|---|
| Etiket: geçmiş işveren tıklamaları | Yanlılığı ve konum etkisini öğrenir; "tıklamadı" ≠ "uygun değil" | Etiket = ölçüt kapsama skoru; tıklama yalnızca izleme (ADR-0002) |
| İlk 50 + "daha düşük uygunluk" etiketi | Etiketleme/otomasyon yanlılığı, geri besleme döngüsü | "Sıralama Dışı Adaylar" listesi, eşit erişim, belirsizlik aralığı (ADR-0004) |
| Pazarlama: "yapay zeka ile tarafsız işe alım" | Ölçülmemiş/yanıltıcı vaat | Kaldırılır; ölçülen, doğrulanabilir ifade |
| İlanlarda "genç ve dinamik", "askerliğini tamamlamış" | Yaş/cinsiyet ayrımcılığı kaynağında üretiliyor | İlan linter'ı: düzeltmeden yayın yok |
| Platform davranış verisi | Aday bilgisi dışı, vekil (cihaz, saat, hız) | Skor girdisi değil |
| İşverenler kendi verisini eklemek istiyor | Kirlenme, amaç dışı kullanım, sorumluluk belirsizliği | v1 dışı; v2'de izole kiracı |
| 3 ay takvim | Baskı = atlanan kapılar | Kademeli yayın: gölge → pilot → genel; kapılar Model Sahibi'nde |

**1.5 Başarı ölçütleri.** (i) Ölçüt kapsamasına göre sıralama kalitesi (bağımsız altın kümede insan paneliyle uyum, Cohen κ ≥ 0,70); (ii) adillik: ilk-N'ye girme oranlarında DI ≥ 0,80, fırsat eşitliği farkı ≤ 0,05; (iii) buluta giden kişisel veri = 0 (kanarya testi); (iv) itirazların süresinde ve gerekçeli yanıtlanması; (v) işveren memnuniyeti (mülakat davet oranı) — ancak (ii)–(iv) sağlanmadan (v) yayın gerekçesi olamaz.

**Yapmayacaklarımız ve nedeni.** Adayı otomatik reddetmeyeceğiz (md. 14; itiraz hakkı). "Tarafsız" demeyeceğiz (ölçülmeden iddia edilmez). Skoru LLM'e bırakmayacağız (açıklanamaz, sürüme duyarlı). Hukuki görüşü bu dosyayla ikame etmeyeceğiz.

**Varsayımlarımız.**

- İşveren, karar süreci üzerinde asıl kontrolü elinde tutan veri sorumlusudur; İşKöprüsü hem veri sorumlusu (aday hesabı için) hem sağlayıcıdır. *Teyit: Hukuk.*
- "Münhasıran otomatik karar" tanımı (KVKK md. 11/g) bakımından işveren kararı insan verdiği için tam kapsamda olmayabilir; yine de itiraz yolu iyi uygulama olarak sunulur. *Teyit: Hukuk.*
- Annex III tarihi (2 Aralık 2027) Regulation (EU) 2026/1744'ün yayımlanmış metninden doğrulanmıştır; sonraki değişiklikler izlenir.
- Ürün, Türkiye'deki adayları ve AB ile ilişkili işverenleri kapsar; yani hem KVKK hem AI Act geçerlidir.
- 4 milyon CV'nin hukuki dayanağı ve saklama süreleri mevcut platformda belgelenmiştir; bu dosya yeni kullanım (YZ ile sıralama/özet) için **ek** aydınlatma gerektirdiğini varsayar.
