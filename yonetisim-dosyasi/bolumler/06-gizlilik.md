## Gizlilik, güvenlik ve KVKK

**6.1 Sınıflandırma ve karar.** Özel nitelikli veri (KVKK md. 6) ile "ayrımcılık riski taşıyan" veri aynı şey değildir; ikincisi hukuken özel nitelikli sayılmasa da skorda kullanılması yasaklı vekil sorunudur (Bölüm 7).

| Veri | Sınıf | Karar |
|---|---|---|
| Ad-soyad, telefon, e-posta, adres, TC kimlik no, IBAN, profil URL'si | Kişisel veri (doğrudan tanımlayıcı) | LLM'e giderken **maskelenir**; analizde takma ad |
| Fotoğraf | Kişisel veri (yüz tanıma yapılırsa biyometrik = özel nitelikli; **yapmıyoruz**) | Skorda kullanılmaz; LLM'e gitmez; saklama yalnızca bronze |
| Doğum tarihi, yaş, cinsiyet, medeni durum, askerlik, uyruk | Kişisel veri, **dolaylı hassas** | Gold'a girmez; LLM'e giderken **kaldırılır**; yetişkin bayrağı yeterli |
| Engel durumu, sağlık, kan grubu | **Özel nitelikli** (sağlık) | Toplanmaz; CV'de bulunursa LLM'e giderken kaldırılır, olay günlüğü |
| Din/mezhep, dernek-sendika üyeliği, etnik köken, siyasi görüş | **Özel nitelikli** | Toplanmaz; CV'de bulunursa kaldırılır |
| Gönüllü beyan (cinsiyet, yaş bandı, bölge) | Kişisel veri, D | Yalnızca denetim deposu; açık rıza; etnik köken/din/sağlık sorulmaz |
| Okul/şirket adı, deneyim, beceri | Kişisel veri (iş bilgisi) | Skorda yalnızca standartlaşmış beceri/süre; okul/şirket adı özniteliği değil |

**6.2 Maskeleme, takma adlandırma, anonimleştirme.** Üçü farklı garanti verir; karıştırılması en sık hatadır.

| Yöntem | Ne yapar | Hâlâ kişisel veri mi? | Nerede kullanıyoruz |
|---|---|---|---|
| **Maskeleme/kaldırma** (`[TELEFON]`, `[KALDIRILDI]`) | Değeri metinden çıkarır | Kaynak veri duruyor → evet; çıkan metin **tanımlayıcısızdır ama dolaylı tanımlama kalabilir** | Buluta giden her metin (PII Guard) |
| **Takma adlandırma** (HMAC) | Kimliği tutarlı anahtara çevirir; anahtar ayrı saklanır | **Evet**, anahtarla geri bağlanabilir | Gold profil, karar günlüğü, tıklama verisi |
| **Anonimleştirme** (k-anonimlik ≥ 30; küçük hücre bastırma) | Bireyin geri tanımlanmasını makul çabayla imkânsız kılar | Başarılıysa **hayır** | Adillik raporları, dış paylaşım |

*Uyarı:* CV serbest metni anonimleştirilmesi en zor veridir (okul + yıl + şirket birleşimi kişiyi tek başına tanımlayabilir). Bu yüzden LLM'e giden metin "anonim" değil, **"maskeli kişisel veri"** olarak ele alınır ve sözleşme/aktarım yükümlülükleri (6.4) yürürlükte kalır. Diferansiyel gizlilik v1 kapsamında değildir.

**6.3 Erişim modeli (RBAC + ABAC, en az yetki).**

| Rol \ Katman | Bronze | Silver | Gold | Denetim deposu | Karar günlüğü |
|---|---|---|---|---|---|
| Emanetçi (servis hesabı) | oku/yaz | oku/yaz | oku/yaz | – | yaz |
| Veri bilimci | – | **maskeli** görünüm | örneklenmiş | – | agrega |
| Skor/Özet servisi | – | – | oku | – | yaz |
| İşveren kullanıcı | – | – | **yalnızca kendi ilanı** (ABAC) | – | kendi ilanının listesi |
| Risk ve Uyum | – | – | denetim | **oku (agrega)** | oku |

ABAC koşulları: `ilan_sahibi == kullanıcı_kurumu`, `amaç == değerlendirme`, `oturum_zamanı` sınırı, yüksek hacimli dışa aktarmada ek onay. Erişim istekleri ve onaylar günlüğe yazılır.

**6.4 Hukuki dayanak ve aktarım.** (Hukuk teyidi gerekir.) Başvuruların işlenmesi: sözleşmenin kurulması/ifası ve hukuki yükümlülük (md. 5/2); YZ ile sıralama ve özet için ek **aydınlatma** (md. 10) ve gerekiyorsa meşru menfaat dengesi. Gönüllü beyan: **açık rıza**, ayrı ekranda, geri alınabilir, reddetmenin sonucu yok. Özel nitelikli veri: **toplamıyoruz**; bir CV'de rastlanırsa işleme dışı bırakılır (AI Act'ta yanlılık tespiti için özel nitelikli veri işleme istisnası, Dijital Omnibus ile md. 10(5)'ten çıkarılıp yeni **md. 4a**'ya taşınmıştır; şartları sıkıdır: kesinlikle gerekli olma, anonim/sentetik veriyle yapılamama, takma ad ve sıkı erişim, üçüncü taraflara aktarmama, yanlılık giderilince veya saklama süresi bitince silme. İhtiyaç duymadığımız için kullanmıyoruz; gönüllü beyan alanları KVKK md. 6 anlamında özel nitelikli veri değildir). Bulut LLM: veri işleyen; DPA, sıfır saklama, eğitimde kullanmama, alt işleyen listesi şartı; **yurt dışına aktarım** md. 9 (7499 sayılı Kanun'la, RG 12.03.2024, yeni rejim: yeterlilik kararı veya uygun güvenceler — standart sözleşme, bağlayıcı şirket kuralları, taahhütname; standart sözleşmede Kurum'a 5 iş günü içinde bildirim; KVKK'nın resmî sayfalarına göre) — *uygulanacak yöntem ve sözleşme metni Hukuk tarafından belirlenmeli*. Bunlar sağlanmadan üretime çıkış yok (RACI satır 7–8).

**6.5 Aydınlatma metninde cevaplanacak sorular.** (1) Verimi kim işliyor ve kime ulaşırım? (2) Hangi verilerim, hangi kaynaktan? (3) Ne amaçla — özellikle **yapay zekayla sıralama ve özet** için mi? (4) Hukuki sebep nedir; gönüllü beyan zorunlu mu? (5) Verim kimlere, **hangi ülkeye** (bulut LLM) aktarılıyor, neyi göndermiyorsunuz? (6) Ne kadar saklanıyor? (7) Sıralama sonucuna nasıl **itiraz** ederim, kim bakar, ne kadar sürer (md. 11/g; AI Act md. 26(11), 86)? (8) Haklarım (erişim, düzeltme, silme) ve başvuru yolu nedir?

**6.6 Güvenlik ve olay.** Aktarımda ve beklemede şifreleme; anahtarlar gizli yönetiminde (kodda değil); değiştirilemez erişim günlüğü; bulut istemcisi için istek başına kapı kararı. **İhlal bildirimi:** kişisel veri ihlalinde veri sorumlusu en kısa sürede ve Kurul kararı uyarınca **72 saat içinde** Kurul'a, gerektiğinde ilgili kişiye bildirir (md. 12/5); AI Act md. 73 *ciddi olay* (temel hakların ihlali dahil) bildirimi ayrı bir yoldur (RACI satır 10; Bölüm 8 olay planı).

**6.7 Çalışan bileşen: PII Guard (`pii_guard/`).** Bölüm 6'nın teknik kontrolü kodla çalışır: kişisel veriyi maskeler, özel/dolaylı hassas alanı kaldırır, temizlenen metni yeniden tarar; kalıntı varsa **BLOCK** verir (ADR-0003). Sentetik, taze test kümesinde (600 CV) tür-duyarlı **precision 1,000, recall 0,997**; doğrudan tanımlayıcılarda harf-rakam ağırlıklı **sızıntı %0,29**; kaçıranların tamamı serbest metinde, sözlük dışı ve ipucu sözcüğü olmayan adlardır. Yalnızca ad sözlüğü kullanan taban çizgisinde ad sızıntısı **%83** ve Türkçe dışı kökenli adlarda recall **0,00**: *tek kaynaklı tespit, eşit olmayan korumadır*; çok kaynaklı tasarım bu yüzden seçildi. **Bu sayılar iyimserdir** (veri ve kurallar aynı ekipten, biçimler gerçek CV'lerden düzenli); üretimden önce gerçek örneklemle yeniden ölçülmelidir. **Dürüst sonuç:** M5 eşiği (0) mevcut tespitle sentetik veride bile karşılanmıyor; kalıntı denetimi (BLOCK) yalnızca e-posta/telefon/TC/IBAN'ı yakalar, serbest metindeki ad geçebilir. Yayın öncesi ya tespit iyileştirilir (ad sözlüğü genişletme, v2'de makine öğrenmeli tespit) ya da Risk ve Uyum + Hukuk kalan riski **yazılı** kabul eder; bu bir yayın kapısıdır. Bilinen kör noktalar testlerde `expectedFailure` olarak belgelenmiştir.

**Yapmayacaklarımız ve nedeni.** Yüz tanıma/biyometrik analiz yapmayacağız (özel nitelikli, gereksiz). Özel nitelikli veri toplamayacağız. Maskelenmiş metni "anonim" diye adlandırmayacağız. Aday verisini LLM sağlayıcısının model eğitiminde kullanmasına izin vermeyeceğiz. Anahtarları koda gömmeyeceğiz.

**Varsayımlarımız.**

- Hukuk, md. 5/2 dayanaklarını ve gönüllü beyan için açık rızayı onaylar; onay yoksa denetim deposu açılmaz (adillik izleme **kısıtlanır**, bu kabul edilen bir risktir).
- LLM sağlayıcısı sıfır saklama ve eğitimde kullanmama taahhüdü verebilir; veremezse şirket içi (on-prem) model değerlendirilir (ADR-0003).
- Kurul'un 72 saatlik ihlal bildirimi uygulaması (2019/10 sayılı karar) KVKK'nın resmî sitesindeki duyuruda yer almaktadır; 7499 sayılı Kanun md. 9'u değiştirmiştir, md. 12/5 ve 72 saatlik uygulama için değişiklik bulunamamıştır; yine de yayın öncesi Hukuk teyit eder.
- KVKK md. 6 ve md. 9'daki 2024 değişiklikleri bu dosyada yalnızca çerçeve düzeyinde ele alınmıştır; tam metin Hukuk tarafından uygulanır.
- Takma ad anahtarı bir gizli yönetim servisinde tutulur ve rotasyonu vardır.
