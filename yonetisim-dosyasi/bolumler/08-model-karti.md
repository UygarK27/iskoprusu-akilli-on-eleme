## Model kartı, açıklanabilirlik ve izleme

**8.1 Model kartı (v0.1 — tasarım aşaması).** *Mitchell vd. (2019) çerçevesi. Bu sürümde "hedef" sütunu tasarım eşiğidir; yalnızca "sentetik ölçüm" sütunu gerçekten ölçülmüştür. Üretim verisi üzerinde ölçüm yoktur.*

<div class="mcard" markdown="1">

| Bölüm | İçerik |
|---|---|
| **Model ayrıntıları** | *Uygunluk Skoru v0.1* (deterministik, kural tabanlı ölçüt kapsaması) + *Özet Servisi* (bulut LLM; sağlayıcı ve sürüm sözleşmede sabitlenir). Sahip: Model Sahibi (YZ Ürün Lideri). Öğrenen bileşen **yoktur**; v2'de öğrenilmiş sıralayıcı ayrı model kartı ve onay gerektirir |
| **Amaçlanan kullanım** | İşveren İK uzmanının, kendi ilan ölçütlerine göre başvuruları incelemesine **yardımcı öneri**. Kullanıcı: işveren İK. Etkilenen: adaylar |
| **Kullanım dışı** | Otomatik red/eşik altı eleme; kişilik, "potansiyel" veya değer tahmini; ilan dışı amaç (terfi, işten çıkarma, ücret); işverenin korunan özelliğe dayalı ölçüt koyması |
| **Girdiler / çıktılar** | Girdi: yalnızca `gold.aday_yapilandirilmis_profil` + ilan ölçütleri. Çıktı: skor 0–100, kriter dökümü, kanıt aralıkları, belirsizlik aralığı, kanıta dayalı ≤ 5 cümlelik özet ("YZ üretimi" etiketli) |
| **Faktörler (kırılımlar)** | Cinsiyet, yaş bandı, bölge (gönüllü beyan; yalnızca denetim); dosya biçimi, dil, yurtiçi/yurtdışı eğitim; cinsiyet × yaş bandı kesişimi |
| **Eğitim/değerlendirme verisi** | Eğitim verisi yok (kural tabanlı). Değerlendirme: bağımsız kör panel altın küme (**henüz oluşturulmadı**); sentetik simülasyon ve sentetik CV'ler (`tools/`) |
| **Metrikler** | **Hedef → sentetik ölçüm:** DI cinsiyet ≥ 0,80 → 0,94 · DI yaş ≥ 0,80 → 0,97 · fırsat eşitliği farkı ≤ 0,05 → −0,00 · kesişimsel min/max ≥ 0,80 → 0,86 · altın kümeyle panel uyumu κ ≥ 0,70 → *ölçülmedi* · buluta giden doğrudan tanımlayıcı sızıntısı **0 → %0,29 (hedef karşılanmıyor; aşağıya bakınız)** |
| **Etik değerlendirmeler** | AI Act Annex III 4(a) yüksek risk; yasaklı vekil alanlar girdide yok (M6 = 0); özel nitelikli veri toplanmaz; insan gözetimi (ADR-0004); aday itiraz yolu; sıralama kimseyi otomatik elemez |
| **Uyarılar ve sınırlılıklar** | Skor ilan ölçütü kalitesine bağlı. **Özet, skorun gerekçesi değildir** (gerekçe kriter dökümüdür). Türkçe/İngilizce dışı ve görsel ağırlıklı CV'lerde ayrıştırma zayıf. Gönüllü beyan seçilim yanlılığı taşır. Sentetik sonuçlar mekanizmayı gösterir. **Kalıntı gizlilik riski:** PII Guard kalıntı denetimi (BLOCK) yalnızca e-posta/telefon/TC/IBAN'ı kapsar; sözlük dışı, bağlamsız ve serbest metindeki **ad bilgisi sızabilir**. Kabul edilebilirliği Risk ve Uyum + Hukuk onaylar; gerçek örneklemle ölçülmeden yayın yok |
| **Öneriler / izleme** | Kademeli yayın (gölge → pilot → genel); haftalık adillik ve kanarya raporu; itiraz kanalı: aday portalı; iletişim: Model Sahibi |

</div>

**8.2 Açıklama düzeyleri.** "Açıklama", herkese aynı şey değildir; her düzey farklı bir soruyu yanıtlar.

| Düzey | Soru | İçerik ve biçim | Sınır |
|---|---|---|---|
| **İşveren** | "Bu aday neden bu sırada?" | Kriter bazlı döküm (zorunlu/tercih; karşılandı/karşılanmadı/bilinmiyor), her kriter için CV'deki kanıt aralığı, belirsizlik aralığı. Özet yanında "YZ üretimi, gerekçe değildir" notu | Skor öneridir; geçersiz kılınabilir |
| **Aday** | "Sonuç neden böyle? Ne yapabilirim?" | Düz dille 2–3 gerekçe ("ilanın istediği X sertifikası profilinizde bulunamadı"), itiraz düğmesi, insan incelemesi süresi | Diğer adayların verisi gösterilmez; model iç ayrıntıları paylaşılmaz |
| **Denetçi / Risk ve Uyum** | "Bu karar yeniden üretilebilir mi, adil miydi?" | Karar günlüğü: model/kural/veri/istem/LLM sürümü, girdi profil sürümü (zaman yolculuğu), skor, kriter dökümü, geçersiz kılma, kapı kararı (PII Guard) | Ham kişisel veri günlükte yok; takma adlı |

*Neden SHAP/LIME değil?* Skor zaten **şeffaf bir kural/kapsama hesabıdır**; yaklaşık (post-hoc) açıklayıcıya gerek yoktur ve SHAP/LIME gibi yöntemler modelin davranışına yaklaşım yapar, **nedensel kanıt değildir**. v2'de öğrenilmiş sıralayıcı gelirse bu sınırlamayla birlikte kullanılacak, açıklama kalitesi (kararlılık, sadakat) ayrıca test edilecektir. LLM özetinin "açıklama" sanılması bilinen bir tuzaktır; bu yüzden özet gerekçeden **ayrı** sunulur.

**8.3 İzleme.** Drift iki türdür: **veri (girdi) driftı** — profil dağılımı değişir (örn. yeni CV biçimi, yeni sektör), PSI ile ölçülür; **kavram driftı** — girdi ile "uygunluk" arasındaki ilişki/ölçüt anlamı değişir (etiket olmadığı için doğrudan ölçülemez; bağımsız altın küme, itiraz kabul oranı ve geçersiz kılma oranıyla yakalanır).

| Metrik | Sıklık | Uyarı / alarm eşiği | Eylem | Sahip |
|---|---|---|---|---|
| PSI: girdi dağılımı (deneyim yılı, beceri sayısı, parse güveni) | Haftalık | 0,10 uyarı · 0,25 acil | İnceleme; yeniden doğrulama; gerekirse gölgeye dön | VB → MS |
| Grup bazlı ilk-N seçilme oranı, DI (cinsiyet, yaş, kesişimsel; n ≥ 30) | Haftalık | < 0,90 uyarı · < 0,80 alarm | Alarm: olay açılır (8.4), kill switch değerlendirilir | RU / MS |
| Fırsat eşitliği farkı (altın küme) | Aylık | \|fark\| > 0,05 | Kök neden analizi (ölçüt/vekil/ayrıştırma) | RU / VB |
| İşveren geçersiz kılma oranı ve yönü | Aylık | Belirli bir gruba karşı sistematik kayma | İşverene bildirim; ölçüt/ilan incelemesi | MS |
| "Sıralama Dışı Adaylar" listesi açılma oranı | Aylık | < %10 (varsayım) | Arayüz/eğitim iyileştirmesi (otomasyon yanlılığı sinyali) | ÜM |
| İtiraz oranı ve **kabul oranı** | Haftalık | Kabul > %20 (varsayım) | Kural/ölçüt incelemesi (kavram driftı sinyali) | AD → MS |
| LLM özet sadakati (100 örnek): kanıt dışı iddia; yasaklı ifade filtresi tetiklenmesi | Haftalık | Kanıt dışı > %2 | Özet kapatılır; istem/model gözden geçirilir | MS |
| PII kanarya testi (M5) | Haftalık + her sürümde | **0** | LLM çağrıları durur; olay açılır | RU / EM |
| LLM sürüm regresyonu (sabit regresyon seti) | Sağlayıcı değişikliğinde | Fark > eşik | Sürüm sabitlenir/geri dönülür | MS |
| Veri kalitesi M1–M4 | Haftalık | Bölüm 3 eşikleri | Bölüm 3 eylemleri | VG |

**8.4 Olay planı (5 adım).** Olay örnekleri: PII sızıntısı; adillik alarmı; ayrımcı/uydurma özet; istem enjeksiyonu; yetkisiz erişim.

| Adım | Ne yapılır | Kim | Süre hedefi |
|---|---|---|---|
| 1. Tespit ve sınıflandırma | Alarm, itiraz kalıbı veya dış ihbar → olay kaydı, şiddet (S1 kritik … S3 düşük) | RU | Aynı gün |
| 2. Sınırlandırma | **Kill switch**: skor/LLM kapanır, nötr sıralamaya (başvuru tarihi) zarif geri dönüş; erişimler kısılır | MS (yetki), EM (uygular) | S1: saatler içinde |
| 3. Değerlendirme | Etkilenen aday/işveren sayısı, kök neden, hukuki bildirim gereği | RU + HK + VB | 24–48 saat |
| 4. Bildirim | Kişisel veri ihlali → **Kurul'a 72 saat** ve gerekirse ilgili kişilere (md. 12/5); AI Act ciddi olay → yetkili makam (md. 73; süreler olay türüne göre değişir, genel durumda en geç 15 gün — teyit); işverenler ve etkilenen adaylar | HK (A: RU) | Süreye göre |
| 5. Düzeltme ve öğrenme | Kök neden düzeltilir, kanarya/test eklenir, **model kartı ve ADR güncellenir**; yeniden yayın için go-live kapıları baştan | MS | ≤ 2 hafta |

**8.5 Değişiklik yönetimi.** Her skor kuralı, MDM kuralı, istem veya LLM sürümü değişikliği sürümlenir. **Yeniden eğitim / kural değişikliği → adillik testi + yeni model kartı + Model Sahibi onayı + gölge karşılaştırma** olmadan yayına çıkmaz. Piyasa sonrası izleme planı (md. 72) bu bölümdeki tablodur.

**Yapmayacaklarımız ve nedeni.** Özeti skorun gerekçesi gibi sunmayacağız. Sağlayıcı sürümü değişince "çalışıyor" diye geçmeyeceğiz (regresyon seti). Otomatik kendini yeniden eğiten döngü kurmayacağız (geri besleme döngüsü; Bölüm 7). Ölçülmeyen metriği model kartına "ölçüldü" diye yazmayacağız (kartta *ölçülmedi* açıkça görülür).

**Varsayımlarımız.**

- Sağlayıcı, model sürümünü sabitleme ve değişiklikten önce bildirim taahhüdü verir; vermezse şirket içi modele geçiş değerlendirilir.
- Bölüm 8.3'teki yüzde eşikleri (%10, %20, %2) tasarım hedefidir; gölge modda kalibre edilir.
- MS kill switch'i gerçekten kullanabilecek teknik yola (EM tarafından uygulanan geri dönüş) sahiptir; bu yol yayın öncesinde **tatbikatla** denenir.
- AI Act md. 73 süreleri ve KVKK 72 saat uygulaması yayın öncesi Hukuk tarafından teyit edilir.
