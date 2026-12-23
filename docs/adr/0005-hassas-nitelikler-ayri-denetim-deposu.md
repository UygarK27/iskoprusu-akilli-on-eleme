# ADR-0005: Cinsiyet/yaş bandı/bölge yalnızca ayrı, kısıtlı "Adillik Denetim Deposu"nda tutulur

- **Durum:** Kabul edildi (v1)
- **Karar sahipleri:** Risk ve Uyum (KVKK), Hukuk, Veri Sahibi
- **İlgili bölümler:** Yönetişim Dosyası Bölüm 6, 7

## Bağlam
Adilliği ölçmek için hangi gruplara hangi oranda ne olduğunu bilmek gerekir; ama model ve işveren bu bilgiyi görmemelidir. "Sütunu silelim" yaklaşımı ölçümü de ortadan kaldırır.
Cinsiyet/yaş gibi bilgiler tek başına özel nitelikli sayılmasa da ayrımcılık riski taşır; etnik köken/din gibi alanlar ise KVKK md. 6 kapsamındadır ve toplanmaz.

## Karar
1. Adaylardan **isteğe bağlı, gönüllü, ayrı ekranda** beyan alınır (cinsiyet, yaş bandı, bölge). Beyan etmeyenin başvurusu hiçbir şekilde etkilenmez; "belirtmek istemiyorum" seçeneği vardır. Etnik köken/din/sağlık **toplanmaz**.
2. Depolama **ayrı şema/kısıtlı hesap**: yalnızca Risk ve Uyum okuyabilir; model eğitimi, skor servisi, işveren arayüzü ve veri bilimciler erişemez. Aday kimliğine ancak takma adlı anahtar ile bağlanır; sorgular **agrega** (n ≥ 30) döner.
3. Kullanım amacı yalnızca **adillik denetimi ve istatistik**; amaç değişikliği yeni aydınlatma ve hukuki dayanak gerektirir. Saklama süresi: 24 ay, sonra anonimleştirme/silme.
4. Küçük gruplarda yeniden tanımlama riski için küçük hücre bastırma (k-anonimlik ≥ 30 raporlama eşiği).
5. Hukuki dayanak (md. 5/2 ve açık rıza ayrımı) **Hukuk tarafından** teyit edilir; açık rıza gerekiyorsa beyan formu bunu ayrı bir onay olarak sunar.

## Değerlendirilen alternatifler
| Alternatif | Sorun |
|---|---|
| Hiç toplamamak, ad/CV'den tahmin etmek | Tahmin hatalıdır ve ayrıca profil çıkarmadır; denetimin kendisi bir gizlilik ihlali olur. |
| Aynı gold tabloda tutmak | Model/işveren erişimi riski; yanlışlıkla öznitelik olarak kullanılma. |
| Üçüncü taraf denetçiye ham vermek | Aktarım riski; agrega ve yetkilendirilmiş sorgu yeterli. |

## Sonuçlar
- **+** Ölçüm yapılabilir, kullanım engellenir (amaç sınırlaması, md. 4).
- **−** Gönüllü beyan **seçilim yanlılığına** açıktır (beyan edenler temsilî olmayabilir); raporlarda yanıt oranı ve belirsizlik yer alır.
- **−** Küçük bölgeler/gruplar için ölçüm güvenilir değildir; bu sınırlılık rapora yazılır.
