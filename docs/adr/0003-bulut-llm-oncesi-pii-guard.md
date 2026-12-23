# ADR-0003: Bulut LLM'e giden her metin PII Guard kapısından geçer; özet skoru değiştiremez

- **Durum:** Kabul edildi (v1) — çalışan bileşen: `pii_guard/`
- **Karar sahipleri:** Risk ve Uyum (KVKK), Hukuk, Emanetçi
- **İlgili bölümler:** Yönetişim Dosyası Bölüm 4, 6, 8

## Bağlam
Ürün, her aday için 5 cümlelik özet üretmek üzere bulut LLM API'si çağıracak. CV'ler ad, telefon, adres, e-posta, bazen TC kimlik no, fotoğraf, medeni durum, sağlık/engel
bilgisi içerir. Bulut sağlayıcıya aktarım KVKK md. 9 (yurt dışına aktarım) ve md. 12 (güvenlik) kapsamındadır; özel nitelikli veri (md. 6) ise ayrıca kısıtlıdır.
LLM sağlayıcısı veri işleyendir; yüksek riskli sistem yükümlülüklerini (AI Act) ortadan kaldırmaz. CV metni güvenilmeyen girdidir (istem enjeksiyonu).

## Karar
1. **PII Guard kapısı zorunlu:** (a) doğrudan tanımlayıcılar maskelenir (`[AD_SOYAD]`, `[TELEFON]`…); (b) dolaylı hassas ve özel nitelikli alanlar (doğum tarihi, yaş, medeni durum, askerlik, cinsiyet, uyruk, fotoğraf, din, kan grubu, sağlık/engel, dernek/sendika) **tamamen kaldırılır** (`[KALDIRILDI]`) — maskeleme yetmez, çünkü hedef bu bilgiyi hiç görmemektir; (c) temizlenmiş metin yeniden taranır, hâlâ doğrulanabilir kimlik/iletişim verisi varsa **BLOCK** (LLM'e gönderilmez, Gözetmen kuyruğuna düşer).
2. **Karar kuralı:** `ALLOW` → gönder · `ALLOW_WITH_REVIEW` → özel nitelikli/dolaylı içerik bulundu ve kaldırıldı, olay günlüğe yazılır, gönder · `BLOCK` → gönderme.
3. **Günlükte ham değer yok:** yalnızca tür, sayı, konum. Takma ad modu (HMAC) aynı kişiyi tutarlı biçimde ayırmak gerektiğinde; anahtar kodda değil gizli yönetiminde.
4. **Özet skoru değiştiremez:** skor deterministik servisten gelir; özet servisi yalnızca kanıt aralıklarına dayalı metin üretir; çıktı filtresi korunan özelliklere/ima edilen yaşa-cinsiyete dair ifadeyi engeller; CV metnindeki talimatlar yok sayılır (sistem/istem ayrımı).
5. **Sözleşme şartları (Hukuk):** DPA, sıfır saklama, bölge/aktarım dayanağı, alt işleyen listesi, model sürümü sabitleme. *Hukuk onayı olmadan üretime çıkış yok.*

## Ölçülen sonuç (sentetik, bkz. `reports/degerlendirme_test.md`)
Taze test kümesi (600 CV, geliştirmede kullanılmayan tohum): tür-duyarlı precision 1,000, recall 0,997; doğrudan tanımlayıcılarda harf-rakam ağırlıklı sızıntı %0,29 (tamamı serbest metinde, sözlük dışı, ipucu sözcüğü olmayan adlar).
Yalnızca ad sözlüğü kullanan taban çizgisinde ad sızıntısı %83; ad-soyad recall'u Türkçe kökenli adlarda 0,70, diğer kökenlerde 0,00. **Bu sonuçlar iyimserdir:** veri ve kurallar aynı ekip tarafından yazıldı; gerçek CV'lerde düşük olması beklenir (bkz. Sınırlılıklar).

## Değerlendirilen alternatifler
| Alternatif | Sorun |
|---|---|
| Hiç LLM kullanmamak | Üründen vazgeçmek; oysa risk, tasarımla azaltılabiliyor. Skor zaten LLM'siz çalışıyor; LLM yalnızca özet. |
| Yalnızca "LLM sağlayıcısına güveniyoruz" | KVKK md. 12 teknik tedbir yükümlülüğü sağlayıcı beyanıyla yerine gelmez. |
| Ham metni gönder, sağlayıcı maskelesin | Maskeleme hatası/kesinti durumunda kişisel veri zaten aktarılmış olur. |
| Bulut yerine şirket içi (on-prem) model | Tercih edilebilir bir sonraki adım; v1'de kalite/maliyet/takvim nedeniyle dışarıda. |
| NER modeli (makine öğrenmesi) ile tespit | Faydalı, v2'de eklenebilir; ancak Türkçe ad çeşitliliğinde eğitim verisi yanlılığı yaratır ve kural tabanlı kapı denetlenebilirdir. Kural + kalıntı denetimi şimdilik. |

## Sınırlılıklar (dürüst liste)
- Serbest metinde, sözlükte olmayan ve ipucu sözcüğü taşımayan ad ("Projeyi Hilal Demir ile yürüttük") kaçar → `tests/test_detector.py::KnownLimitations`.
- Küçük harfle yazılmış ad, yazıyla yazılmış telefon numarası kaçar.
- **Okul adı ve mezuniyet yılı** PII Guard kapsamında değildir; bunlar yapılandırılmış profile *deneyim süresi* olarak dönüştürülür ve özete ham olarak gönderilmez (ADR-0002).
- Fotoğraf yalnızca metin işaretinden ("[ekli]") anlaşılır; görsel içerik/OCR kapsam dışı.
- Metrikler sentetik veride; üretime çıkmadan önce **etiketli, rıza/ihtiyaç ilkesine uygun gerçek örneklem** (Risk ve Uyum gözetiminde) ile yeniden ölçülmelidir.

## Sonuçlar (yönetişim etkisi)
- **+** "Neden bu veri buluta gitti?" sorusuna her çağrı için kapı kararı ve sayaç kaydıyla yanıt verilebilir.
- **+** Özel nitelikli içeriğin LLM'e hiç ulaşmaması md. 6 riskini mimari düzeyde azaltır.
- **−** Aşırı temizleme özet kalitesini düşürebilir (örn. "Askerliğimi tamamladım" gibi içerik kaldırılır; bu bilinçli bir tercih).
- **−** Kalıntı risk sıfır değil: kalıntı denetimi (BLOCK) yalnızca e-posta/telefon/TC/IBAN türlerini kapsar, **ad bilgisi sızabilir**; M5 hedefi (0) sentetik veride bile karşılanmıyor. Yayın kapısı: tespit iyileştirilir **veya** Risk ve Uyum + Hukuk kalan riski yazılı kabul eder. Bu yüzden izleme metriği "PII sızıntı oranı" (kanarya CV'lerle haftalık test) olarak Bölüm 3'te yer alır.
