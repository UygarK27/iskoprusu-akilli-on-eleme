## Veri kalitesi planı

**3.1 En kritik üç boyut ve gerekçesi.** Bu üründe kalite sorunu aynı zamanda **adillik** sorunudur: bir alan sistematik olarak bazı gruplarda daha kötü çıkarılıyorsa, o gruplar daha düşük skor alır.

1. **Doğruluk (çıkarım).** Skor, CV'den çıkarılan deneyim süresi, beceri ve sertifikalara dayanır. Yanlış çıkarım doğrudan yanlış sıralamadır. Risk: tablo/iki sütunlu CV'lerde, Türkçe karakter bozulmasında ve İngilizce CV'lerde çıkarım hatası daha yüksek olabilir.
2. **Tutarlılık (standardizasyon).** "İTÜ / İstanbul Teknik Üni. / ITU" aynı varlık olmalı; beceri ve meslek adları taksonomiye eşlenmeli. Risk: yurtdışı okullar ve nadir meslekler daha düşük eşleşir → sistematik dezavantaj.
3. **Bütünlük (eksik alan).** Eksik alan rastgele değildir (MNAR): bakım nedeniyle ara veren, sertifikasını yazmayan aday "eksik" görünür. Risk: eksikliğin cezalandırılması. Karar: eksik = "bilinmiyor", sıfır değil; skor belirsizlik aralığına yansır.

*Diğer boyutlar:* güncellik (başvuru → gold ≤ 15 dk), benzersizlik (mükerrer başvuru) ve geçerlilik (yasaklı alan yok) de izlenir ancak "üç kritik" değildir.

**3.2 Kalite metrikleri.** Eşiği **Veri Sahibi** belirler, ölçümü **Gözetmen** yapar; eşik aşımında eylem önceden yazılıdır.

| # | Metrik (boyut) | Ölçüm | Eşik | Eşik aşımında eylem | Sahip (eşik / ölçüm) |
|---|---|---|---|---|---|
| M1 | Ayrıştırma başarı oranı (bütünlük) | Zorunlu alanları (deneyim, beceri) çıkarılan CV / tüm CV | ≥ %95 | Ayrıştırıcı sürümü dondurulur; başarısız CV'ler Gözetmen kuyruğuna; skor "düşük güven" işaretler | VS / VG |
| M2 | Alan doğruluğu (doğruluk) | Haftalık 200 CV'lik elle doğrulanmış altın örneklem | ≥ %97 | < %95: ayrıştırıcıyı önceki sürüme geri al | VS / VG |
| M3 | MDM eşleşme oranı (tutarlılık) | Okul/işveren adı standart kayda eşlenen / tümü | ≥ %90 | Eşleşmeyenler gözden geçirme kuyruğuna; eşleşme kuralı güncellenir | VS / VG |
| M4 | **Gruplar arası kalite farkı** (doğruluk/bütünlük, adillik) | M1–M3'ün dosya biçimi, dil, yurtiçi/yurtdışı kırılımında en iyi–en kötü farkı | ≤ 3 puan | Fark aşılırsa o kırılımda skor "düşük güven" + RU'ya alarm | VS / VG, RU bilgilendirilir |
| M5 | PII sızıntı oranı (geçerlilik/güvenlik) | Haftalık kanarya CV'ler: buluta giden doğrudan tanımlayıcı sayısı | **0** | LLM çağrıları durdurulur (kill), olay açılır (Bölüm 8) | RU / EM |
| M6 | Yasaklı alan oranı (geçerlilik) | Gold profilde yasaklı alan içeren kayıt | **0** | Hat durur; hatalı dönüşüm sürümü geri alınır | VS / VG |
| M7 | Veri tazeliği (güncellik) | Başvuru → gold gecikmesi p95 | ≤ 15 dk | > 30 dk: uyarı, Emanetçi inceler | VS / EM |
| M8 | Mükerrer başvuru oranı (benzersizlik) | Aynı aday-ilan çifti tekrar sayısı | ≤ %2 | Tekilleştirme kuralı; skor çift sayılmaz | VS / VG |
| M9 | İlan linter ihlal oranı (geçerlilik) | Yayımlanan ilanlarda yasaklı ifade ("genç ve dinamik" vb.) | **0** | Yayın engellenir; işverene düzeltme önerisi | ÜM / VG |

*(VS: Veri Sahibi, VG: Veri Gözetmeni, EM: Emanetçi/Platform, RU: Risk ve Uyum, ÜM: Ürün Müdürü.)*

**3.3 Kaynakta mı, akışta mı düzeltilir?**

| Sorun | Kaynakta düzeltme | Akışta düzeltme | Kararımız |
|---|---|---|---|
| Standart dışı okul/şirket adı | Aday formunda otomatik tamamlama (MDM listesi) | MDM eşleştirme | **İkisi de**; kaynak yeni başvuruları, akış eski 4 M CV'yi kurtarır |
| CV biçimi (tablo, iki sütun, tarama) | İsteğe bağlı yapılandırılmış form alanları | Ayrıştırıcı + "düşük güven" bayrağı | **Akış** (aday yükünü artırmayız) + kaynakta isteğe bağlı form |
| Ayrımcı ilan dili | **İlan linter'ı** (yayın öncesi) | Skorun yasaklı ölçütleri yok saymasıyla | **Kaynak** — sorun orada doğuyor |
| Mükerrer başvuru | Arayüzde aynı ilana tekrar başvuruyu engelle | Tekilleştirme | Kaynak + akış güvenliği |
| Eksik alan (MNAR) | Zorunlu alan koymak (aday kaybı, yan etki) | "Bilinmiyor" + belirsizlik aralığı | **Akış** — eksikliği cezalandırmayız |
| Kişisel veri sızıntısı | Adaya "CV'nize telefon/TC yazmayın" uyarısı | PII Guard | **Akış** (kaynak denetlenemez) |

Kalite kapıları veri yolunda sabittir: ham → silver geçişinde Q1 (M1), silver → gold geçişinde Q2 (M3, M6), buluta çıkışta PII Guard kapısı (M5); bir kapı kırmızıysa veri bir sonraki katmana **ilerlemez** (Ek-A, Diyagram 3).

**Yapmayacaklarımız ve nedeni.** Kalite skorunu tek bir "ortalama" sayıya indirmeyeceğiz (grup farkı gizlenir). Eksik alanı sıfır sayıp adayı cezalandırmayacağız. Aday formunu zorunlu alanla şişirmeyeceğiz (başvuru kaybı ve kişisel veri fazlalığı — md. 4 "ölçülülük").

**Varsayımlarımız.**

- Eşik değerleri (%95, %97, %90, 3 puan, 15 dk) **tasarım hedefidir**; gölge modda gerçek dağılım görüldükten sonra Veri Sahibi tarafından kalibre edilir.
- Haftalık 200 CV'lik elle doğrulama için Aday Destek/Kalite ekibinden insan kapasitesi ayrılır.
- Dosya biçimi, dil ve yurtiçi/yurtdışı kırılımları adayın beyanına değil, **belgenin kendi özelliğine** (dosya türü, dil tespiti, okul ülkesi) göre türetilir; kişi hakkında çıkarım yapılmaz.
- Kanarya CV'ler sentetiktir ve her sürümde güncellenir.
