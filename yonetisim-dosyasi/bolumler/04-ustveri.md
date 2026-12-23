## Üstveri: iş sözlüğü, veri sözleşmesi ve soyağacı

**4.1 İş sözlüğü.** Aynı kelimeyi farklı ekipler farklı anlıyor: "aday" kimi için hesap, kimi için başvuru. Aşağıdaki tanımlar katalogda yayımlanır; her terimin **sahibi** tanımı değiştirme yetkisine sahiptir.

| Terim | Tanım | Sahip | Bağlı veri |
|---|---|---|---|
| **Aday** | Platformda hesabı olan gerçek kişi (bir kişi = bir kayıt, MDM altın kaydı) | Veri Sahibi | `mdm.aday` |
| **Başvuru** | Bir adayın **bir ilana** yaptığı tek gönderim (aday ≠ başvuru ≠ profil) | Ürün Müdürü | `bronze.cv_dosya`, `gold.aday_yapilandirilmis_profil` |
| **Profil (yapılandırılmış)** | Başvurudan çıkarılmış, yasaklı alanlardan arındırılmış ve MDM ile standartlaştırılmış veri | Veri Sahibi | `gold.aday_yapilandirilmis_profil` |
| **Uygunluk Skoru** | Profilin ilanın **zorunlu ve tercih edilen niteliklerini karşılama derecesi** (0–100; kriter bazlı döküm + kanıt aralığı). Tıklama/davet tahmini **değildir**; "kişinin değeri" değildir | Model Sahibi | `gold.uygunluk_skoru` |
| **Zorunlu / Tercih Edilen Nitelik** | İşverenin ilanda yazdığı, yasaklı vekil içermeyen ölçüt; zorunlu karşılanmazsa skor sınırlanır | Ürün Müdürü (işveren tanımlar) | `ilan.olcut` |
| **Mülakat Daveti** vs **Eleme Aksiyonu** | Davet: işverenin adaya mülakat teklifi. Eleme: işverenin adayı süreçten çıkarması. **Sistem hiçbirini yapmaz**; yalnızca işveren kullanıcı yapar ve günlüğe yazılır | Ürün Müdürü | `karar_gunlugu.eylem` |
| **Korunan Özellik ve Vekilleri** | Cinsiyet, yaş, etnik köken, din, engel, medeni durum vb. ve bunların vekili olan alanlar (askerlik, mezuniyet yılı, fotoğraf, ad, ilçe…) | Risk ve Uyum | Bölüm 7 vekil tablosu |
| **Standart Okul/İşveren** | MDM'de tekilleştirilmiş kayıt; adın yazılış biçimlerinden bağımsız | Veri Gözetmeni | `mdm.okul`, `mdm.isveren` |
| **Deneyim Süresi** | Çalışma tarihlerinden **türetilen** toplam/ilgili yıl; ham tarih saklanmaz (yaş çıkarımını önler) | Veri Sahibi | `gold…deneyim_yil_toplam` |
| **Sıralama Dışı Adaylar** | İlk listede yer almayan adaylar; sistem **değerlendirme sunmaz**, eşit erişimle görünür ("daha düşük uygunluk" **değildir**) | Ürün Müdürü | `karar_gunlugu.liste` |

**4.2 Genişletilmiş veri sözleşmesi (8 alan).** Örnek: `gold.aday_yapilandirilmis_profil` (tam YAML: `contracts/aday_yapilandirilmis_profil.yaml`).

| Alan | İçerik |
|---|---|
| 1. Sahiplik | Veri Sahibi: Aday Verisi Alan Sahibi · Gözetmen: Veri Gözetmeni · Emanetçi: Platform Müh. · Model Sahibi: YZ Ürün Lideri |
| 2. Alan (domain) | Aday Profili |
| 3. KPI ilişkisi | Mülakat davet oranı; aday itiraz kabul oranı (kalite/adillik göstergesi); eşleşme süresi |
| 4. Kullanım amacı | **İzinli:** ilana uygunluk skoru; kanıt aralıklı özet. **Yasak:** fotoğraf/yaş/cinsiyet/medeni durum/askerlik/uyruk/okul-şirket adı/ilçe/boşluktan skor türetme; işveren verisiyle birleştirme; pazarlama |
| 5. Erişim seviyesi | Kişisel veri (takma adlı). Skor Servisi: oku; işveren: yalnızca kendi ilanı (ABAC: `ilan_sahibi == kullanıcı_kurumu`, `amaç == değerlendirme`); veri bilimci: maskeli/örneklenmiş; Risk ve Uyum: denetim |
| 6. Soyağacı | Kaynaklar: `silver.cv_alanlar`, MDM tabloları · Dönüşümler: yasaklı alan ayıklama v1.2, MDM standardizasyonu v1.0, deneyim süresi türetme v1.1 · Tüketiciler: `gold.uygunluk_skoru`, `gold.aday_ozeti` |
| 7. Kalite SLA | Tazelik ≤ 15 dk; M1 ≥ %95, M3 ≥ %90, M2 ≥ %97 (Bölüm 3) |
| 8. YZ kullanım durumu | **İzinli — yüksek riskli YZ girdisi** (Annex III 4(a)); onaylar: Model Sahibi, Risk ve Uyum, Hukuk; model kartı: Bölüm 8 |

**Model sözleşmesi (kısa).** *Uygunluk Skoru v0.1* — girdi: yalnızca bu sözleşmedeki alanlar + ilan ölçütleri; çıktı: skor 0–100, kriter dökümü, kanıt aralıkları, belirsizlik; garanti: aynı girdi + aynı sürüm = aynı çıktı (deterministik); kısıt: yasaklı alanlar girdide yoktur (M6 = 0).

**4.3 Uçtan uca soyağacı.** Ek-A Diyagram 3, ham dosyadan karara ve geri bildirime kadar akışı gösterir. Soyağacı üç soruya yanıt vermek için tasarlandı:

1. **"Bu sıralama nasıl çıktı?"** Karar Günlüğü → skor sürümü ve kural seti → gold profil sürümü → silver alanlar → bronze ham dosya → kaynak olay. Her halka sürümlüdür; zaman yolculuğu o günkü tabloyu getirir.
2. **"Şu kuralı değiştirirsem kimler etkilenir?"** (etki analizi). Örnek: MDM eşleşme kuralı değişirse hangi gold profiller ve hangi skorlar yeniden hesaplanmalı? OpenLineage olaylarıyla kural → tablo → tüketici zinciri sorgulanır.
3. **"Bu veri buluta gitti mi?"** Özet Servisi her çağrıda PII Guard kapı kararını, kaldırılan/maskelenen tür sayılarını ve LLM/istem sürümünü günlüğe yazar (ham değer yok).

Katalog (OpenMetadata) sözlüğü, sözleşmeleri, sahipleri ve soyağacını tek yerde gösterir; sözleşmesi olmayan bir tablo gold'a **terfi edemez**.

**Yapmayacaklarımız ve nedeni.** Tek bir "aday" kavramıyla hesap/başvuru/profil karıştırmayacağız (yanlış sayım ve yanlış silme). Soyağacını elle çizilen bir resme indirgemeyeceğiz (güncel kalmaz; olay tabanlı). "Uygunluk"u kişinin değeri gibi sunmayacağız.

**Varsayımlarımız.**

- OpenMetadata/OpenLineage kullanımı ekibin altyapı tercihine uyar; kurumda başka bir katalog varsa aynı sözleşme alanları orada tutulur.
- Skor ölçeği (0–100), kapsama ağırlıkları ve "zorunlu nitelik karşılanmazsa sınırlama" kuralı işverenle pilotta kalibre edilir; sözlük tanımı sabit kalır, katsayılar değişebilir.
- Sözlük terimlerinin sahipleri (özellikle Başvuru → Ürün Müdürü) Bölüm 5'teki roller atandığında teyit edilir.
- Etki analizi, lakehouse tablo meta verisi ve ayrıştırıcı/dönüşüm kodunun OpenLineage olayı yayımlamasına bağlıdır; ilk sürümde ayrıştırıcı ve MDM adımları için elle olay tanımı gerekebilir.
