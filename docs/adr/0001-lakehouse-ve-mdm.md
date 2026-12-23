# ADR-0001: Lakehouse (bronze/silver/gold) + MDM; ayrı veri ambarı ve vektör veritabanı yok

- **Durum:** Kabul edildi (v1)
- **Karar sahipleri:** Veri Sahibi (Aday Verisi Alan Sahibi), Emanetçi (Platform Mühendisliği), Gözetmen
- **İlgili bölümler:** Yönetişim Dosyası Bölüm 2, 3, 4

## Bağlam
İşKöprüsü ~4 milyon özgeçmiş tutuyor. Veriler yapısız (PDF/DOCX), alan değerleri standart dışı (okul/şirket adları "İTÜ", "Istanbul Teknik Üni."
vb.), işverenler kendi verilerini eklemek istiyor ve ürün için 3 aylık takvim var. Aynı veriden hem skor hem özet hem denetim (adillik) üretilecek;
her kararın hangi veri sürümüne dayandığı sonradan gösterilebilmeli (AI Act md. 12 kayıt tutma, md. 11 teknik dosya).

## Karar
1. **Lakehouse**: tek nesne depolama üzerinde tablo formatı (ACID + zaman yolculuğu) ve üç katman:
   *bronze* (ham dosya, yalnızca servis hesabı), *silver* (ayrıştırılmış metin/alanlar), *gold* (sözleşmeli veri ürünleri).
2. **MDM** yalnızca beş varlık için: Aday, Okul/Üniversite, İşveren/Şirket, Pozisyon/Meslek, Beceri taksonomisi. Standartlaştırma gold'a geçişte zorunlu.
3. **Katalog + soyağacı** (OpenMetadata + OpenLineage) ilk günden; her gold tablosunun veri sözleşmesi vardır (bkz. `contracts/`).
4. v1'de **ayrı veri ambarı yok**, **aday özgeçmişi üzerinde vektör veritabanı/gömme (embedding) yok**.

## Değerlendirilen alternatifler
| Alternatif | Neden seçilmedi |
|---|---|
| Klasik DWH + ayrı veri gölü | Yapısız CV'ler gölde, ölçütler ambarda: iki kopya, iki erişim modeli, soyağacı kopar. 3 ay için gereksiz karmaşıklık. |
| Yalnızca göl (şemasız) | "Veri bataklığı" riski: sahip/sözlük/kalite eşiği olmayan dosya yığını; KVKK silme/saklama süresi uygulanamaz. |
| Aday gömmeleri + vektör arama | Gömmeler cinsiyet/yaş/köken gibi bilgiyi örtük taşır; açıklanamaz; silme talebinde (KVKK md. 7/11) gömmeyi kişiden ayırmak zor. v1 kapsamı dışı, ayrı risk değerlendirmesi olmadan açılmaz. |
| İşveren verisini ortak havuza almak | Başka işverenin ölçütüyle/geçmiş kararıyla kirlenme + gizlilik. v1'de yok; v2'de yalnızca izole kiracı (tenant) olarak. |

## Sonuçlar (yönetişim etkisi)
- **+** Zaman yolculuğu: "Bu aday 14 Mart'ta hangi profile ve hangi kural sürümüne göre sıralandı?" sorusu yanıtlanabilir (md. 12, 86).
- **+** Tek erişim modeli: katman bazlı RBAC (bronze: Emanetçi servis hesabı; silver: maskeli görünüm; gold: Skor Servisi + işveren kendi ilanı).
- **+** MDM, "okul/şirket adı" gürültüsünü kaynağında çözer; ama bu alanlar **skor özniteliği değildir** (ADR-0002), yalnızca doğrulama/kalite içindir.
- **−** MDM eşleştirme hataları sistematik olabilir (örn. yurtdışı okullar daha düşük eşleşir) → kalite metriği ve adillik izleme kapsamına alınır.
- **−** Lakehouse operasyon bilgisi gerektirir; Emanetçi rolü kapasite planı yapmalıdır.
