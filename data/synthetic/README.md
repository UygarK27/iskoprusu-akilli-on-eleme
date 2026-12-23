# Sentetik veri — nasıl üretildi?

**Gerçek kişi verisi YOKTUR.** Dosyalar `tools/generate_synthetic_cvs.py` ile, sabit tohumlarla (deterministik) üretilmiştir.

## Yöntem
- Kişiler, betikteki ad/soyad havuzlarından **rastgele birleştirilen kurgusal adlardır**; ad havuzları "ad kökeni" gruplarına ayrılmıştır (Türkçe, Kürtçe, Arapça, Ermenice, Rumca/Yunanca, yabancı). Gruplar **yalnızca ölçüm kolaylığıdır, yaklaşıktır ve kimsenin etnik kökenini belirlemez**; amaç "ad tespiti hangi ad gruplarında daha az koruma sağlıyor?" sorusunu sınamaktır.
- Telefon, e-posta, TC kimlik no, IBAN **algoritmayla üretilir** (TC no sağlama toplamı ve IBAN mod-97 kontrolünü geçecek biçimde; bu yüzden rastgele bir gerçek kişiye denk gelme olasılığı vardır ancak kişi bağlamı kurgusaldır). Gerçek kişi, kurum ya da özgeçmiş kopyalanmamıştır.
- Her kayıt: ham `text` + karakter aralığı olarak **altın etiketler** (`spans`), `style` (klasik/serbest/ingilizce), `origin` (ad grubu), `difficulty` (easy/hard).
- **Çeldiriciler** (kişisel veri sanılabilecek ama olmayan içerik): "Yıldız Teknik Üniversitesi", "Deniz Bank", "Can Holding", yıllar, bütçe tutarları, ISO sertifika numaraları, "Cumhuriyet Mahallesi'nde eğitim verdim", "Evli çiftlere yönelik platform", "Askerlik danışmanlığı yapan portal".

## Bölümler
| Dosya | Amaç | Not |
|---|---|---|
| `cv_dev.jsonl` (300, tohum 11) | Kuralları **geliştirirken** bakılan küme | Bu kümede skor ~1,00'dır çünkü kurallar buna bakılarak yazıldı; **performans kanıtı değildir** |
| `cv_test.jsonl` (600, tohum 33) | **Raporlama** için taze küme | Dev'de bulunan hatalar düzeltildikten sonra üretildi; üzerinde kural ayarı yapılmadı. İçinde dev'de **olmayan** üç yeni serbest metin kalıbı var (genelleme açığını ölçmek için) |
| `cv_test1_seed22.jsonl` (600, tohum 22) | İlk test koşusu | İlk koşuda bulunan telefon biçimi hatası (`0 (551) …` başındaki 0'ın sızması) nedeniyle yeniden üretim yapıldı; şeffaflık için saklandı. `reports/test1_ilk_kosu.md` **eski kod sürümüyle** üretilmiştir; mevcut kodla birebir yeniden üretilemez |

Test kümesi ad kökenlerini **eşit ağırlıkla** örnekler (nüfus dağılımını temsil etmez). Geliştirme kümesi Türkçe adlara ağırlıklıdır.

## Sınırlılıklar
Sentetik veri, gerçek CV'lerin dağınıklığını (tablolar, iki sütun, OCR hataları, emoji, tarama) yansıtmaz; ölçümler **iyimserdir**.
