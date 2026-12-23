## Veri envanteri ve mimari kararı

**2.1 Veri envanteri.** Sınıf: **K** = kişisel veri, **Ö** = özel nitelikli (KVKK md. 6), **D** = dolaylı hassas (ayrımcılık riski taşıyan, özel nitelikli olmayan), **—** = kişisel değil.

| Veri kümesi | İçerik | Kaynak / hacim | Sınıf | v1 kararı |
|---|---|---|---|---|
| Ham CV dosyaları | PDF/DOCX; ad, iletişim, fotoğraf, serbest metin | Adaylar; ~4 M dosya | K, D, bazen Ö (engel, sendika) | Bronze'da saklanır, yalnızca servis hesabı okur; skor girdisi değil |
| Ayrıştırılmış CV metni/alanları | Metin, deneyim, beceri, okul, tarih | Ayrıştırıcı; ~4 M | K, D | Silver; maskeli görünüm dışında kimlikle bağlanmaz |
| Yapılandırılmış profil | Yasaklı alanlardan arındırılmış profil | Silver + MDM | K (takma adlı) | **Gold veri ürünü**; skorun tek girdisi |
| İlan metni ve işveren ölçütleri | Zorunlu/tercih edilen nitelikler | İşverenler; ~25 k işveren | — (ilan dili riskli) | Linter'dan geçer; skor ölçütü |
| Geçmiş tıklama/davet etiketleri | İşveren tıklama ve davet kayıtları | Platform günlüğü | K (takma adlı), D | **Model hedefi değil**; yalnızca denetim, 24 ay, takma adlı |
| Platform davranış verisi | Giriş saati, cihaz, gezinme | Platform | K, D | **Kullanılmaz** |
| Okul/şirket adı (standart dışı) | "İTÜ", "Istanbul Teknik Üni." | CV alanları | D (sosyoekonomik vekil) | MDM ile standartlaştırılır; doğrulama/kalite içindir, skor özniteliği değildir |
| Gönüllü beyan (yeni) | Cinsiyet, yaş bandı, bölge | Aday, ayrı ekran | D | Yalnızca kısıtlı **Adillik Denetim Deposu** (ADR-0005) |
| İşveren-ekstra veri | İşverenin kendi aday havuzu | İşveren talebi | K | **v1 dışı**; v2'de izole kiracı |
| LLM çağrı kaydı | Maskeli istem, yanıt, sürümler | Özet Servisi | K (takma adlı) | Ham değer yok; yalnızca denetim için |
| Karar günlüğü | Skor, gerekçe, sürümler, geçersiz kılma | Skor/Özet Servisi | K (takma adlı) | Eklemeli; AI Act md. 12 |

**2.2 Mimari kararı: lakehouse + MDM.** Kararın özeti (ayrıntı: ADR-0001; diyagramlar Ek-A):

| İhtiyaç | Seçim | Neden |
|---|---|---|
| Yapısız CV'ler + yapısal tablolar + denetim izi | Tek depoda **bronze / silver / gold** katmanları, tablo formatı ile ACID ve **zaman yolculuğu** | "Bu aday o gün hangi profil ve kural sürümüyle sıralandı?" sorusu yanıtlanabilir (md. 12, 86) |
| Standart dışı okul/şirket/meslek adları | **MDM**: Aday, Okul/Üniversite, İşveren/Şirket, Pozisyon/Meslek, Beceri taksonomisi | Tutarlılık kaynağında çözülür; ancak bu alanlar skor özniteliği olmaz |
| Sahip/sözlük/kalite eşiği disiplini | Katalog + soyağacı (OpenMetadata/OpenLineage) ilk günden | Veri bataklığına karşı |
| Hassas verilerin ayrılması | Kısıtlı şema: **Adillik Denetim Deposu** | Ölçüm yapılır, kullanım engellenir |

*Seçmediklerimiz.* Klasik DWH + ayrı göl (iki kopya, soyağacı kopar; 3 aylık takvime gereksiz karmaşıklık). Şemasız göl (sahipsiz veri yığını, KVKK saklama/silme uygulanamaz). **Aday özgeçmişi gömmeleri + vektör veritabanı:** gömmeler cinsiyet/yaş/köken gibi bilgiyi örtük taşır, açıklanamaz, silme talebinde kişiden ayrılamaz; v1'de yok ve ayrı risk değerlendirmesi olmadan açılmaz.

**2.3 Katman, erişim, saklama.**

| Katman | Kim okur | Saklama | Not |
|---|---|---|---|
| Bronze (ham dosya) | Yalnızca Emanetçi servis hesabı | İlan kapanışı + 6 ay (varsayım) | Şifreli; satır düzeyi erişim yok |
| Silver (metin, alanlar) | Veri bilimci: **maskeli** görünüm | İlan + 6 ay | Kimlikle bağ yok |
| Gold (profil, skor) | Skor Servisi; işveren yalnızca kendi ilanı | Karar günlüğü: 24 ay, takma adlı | Veri sözleşmesi geçerli |
| Adillik Denetim Deposu | Yalnızca Risk ve Uyum | 24 ay, sonra anonimleştirme | Agrega sorgu, n ≥ 30 |

**Yapmayacaklarımız ve nedeni.** Veri ambarı ve vektör veritabanını v1'de kurmayacağız (karmaşıklık ve örtük hassas bilgi). Ham CV'yi analiz ortamına kopyalamayacağız (yalnızca maskeli görünüm). İşveren verisini ortak havuza almayacağız (kirlenme, amaç dışı kullanım).

**Varsayımlarımız.**

- Mevcut platform CV'leri bir nesne depolamada tutuyor ve olay (event) akışı sağlayabiliyor; yoksa Alım Servisi ilk iş paketidir.
- ~4 M CV'nin yalnızca aktif ilanlara başvuran kısmı v1'de işlenir; eski CV'lerin toplu yeniden işlenmesi ayrı hukuki dayanak gerektirir.
- Saklama sürelerinin (ilan + 6 ay; 24 ay) **Hukuk tarafından** teyit edilmesi gerekir; sayılar tasarım varsayımıdır.
- MDM için dış referans listeleri (YÖK üniversite listesi, meslek sınıflaması) lisans/erişim açısından kullanılabilir.
- Bulut sağlayıcı (lakehouse) yalnızca Türkiye/AB bölgelerinde veri tutar; aktarım dayanağı Bölüm 6'dadır.
