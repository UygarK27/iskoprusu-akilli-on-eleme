## Sahiplik ve RACI

**5.1 Roller.** Roller yeni bir kadro değil, **mevcut unvanlara atanan hesap verebilirliklerdir** (non-invasive yaklaşım: kimin zaten ne yaptığını kayda alırız). Kritik ayrım: *modeli yapan* (Veri Bilimci) ile *hesap veren* (Model Sahibi) aynı kişi değildir; itirazı ve olayı **Model Sahibi** karşılar.

| Kısa | Rol | Atandığı unvan (varsayım) | Hesap verdiği şey |
|---|---|---|---|
| VS | Veri Sahibi | Aday Verisi Alan Sahibi (iş direktörü) | Verinin amacı, kalite eşikleri, erişim onayı (denetim deposu hariç) |
| VG | Veri Gözetmeni | Veri Kalitesi / Katalog sorumlusu | Sözlük, kalite ölçümü, sözleşme bakımı |
| EM | Emanetçi | Platform Mühendisliği lideri | Depolama, yedek, erişim altyapısı, işletim |
| MS | Model Sahibi | YZ Ürün Lideri (**Ürün Müdürü değil**) | Skor/özet davranışı, yayın kapıları, kill switch, itiraz yanıtı |
| VB | ML/Veri Bilimci | Veri bilimci ekibi | Modeli/kuralı geliştirmek, ölçümü üretmek |
| RU | Risk ve Uyum | KVKK/Uyum sorumlusu (bağımsız hat) | Adillik, gizlilik denetimi, olay yönetimi |
| HK | Hukuk | Şirket hukuk müşaviri | Hukuki dayanak, sözleşmeler, bildirim |
| ÜM | Ürün Müdürü | Akıllı Ön Eleme ürün müdürü | Ürün kapsamı, takvim, arayüz, ilan linter kuralları |
| AD | Aday Destek Lideri | Müşteri/aday destek | İtiraz inceleme süreci ve süresi |

**5.2 RACI matrisi.** R: yapar · **A: hesap verir (satır başına tam bir tane)** · C: danışılır · I: bilgilendirilir · A/R: aynı kişi hem yapar hem hesap verir.

| # | Faaliyet | VS | VG | EM | MS | VB | RU | HK | ÜM | AD |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Kalite eşiklerini belirleme | **A/R** | R | C | C | I | I | – | C | I |
| 2 | Etiket/hedef tanımını değiştirme | C | I | I | **A** | R | C | C | C | I |
| 3 | Skor/özet sürümünü yayına alma (go-live) | C | I | R | **A** | R | C | C | C | I |
| 4 | Adillik ölçümü ve haftalık raporlama | I | C | C | C | R | **A** | I | I | I |
| 5 | Kill switch / geri çekme kararı | I | I | R | **A/R** | C | C | I | I | I |
| 6 | Aday itirazını inceleme ve yanıtlama | I | I | – | C | C | C | C | I | **A/R** |
| 7 | KVKK aydınlatma metni ve hukuki dayanak | C | I | I | C | I | R | **A** | C | I |
| 8 | Bulut LLM sözleşmesi (DPA, saklama, aktarım) | I | I | C | C | I | R | **A** | I | – |
| 9 | PII Guard kuralları ve kanarya testleri | I | C | R | C | R | **A** | I | I | – |
| 10 | Sızıntı/ayrımcılık olayı yönetimi ve bildirim | C | C | R | R | C | **A** | R | I | I |
| 11 | İlan linter kuralları | I | R | C | C | I | C | C | **A** | I |

**5.3 Öngörülen çatışmalar ve çözümleri.**

| Çatışma | Neden doğar | Çözüm |
|---|---|---|
| **Takvim vs yayın kapıları** (ÜM ↔ MS/RU) | 3 aylık teslim baskısı; kapılar zaman alır | Go/no-go yetkisi **MS'de** (satır 3); ÜM danışılır, veto edemez. Kapılar ve süreleri baştan takvime yazılır. Anlaşmazlık: Risk Komitesi'ne (Genel Müdür/CTO) yükseltme, 48 saat |
| **Hız vs kill switch** (ÜM ↔ MS) | Alarmda ürün durdurma maliyeti | Karar MS'de (satır 5); ÜM yalnızca bilgilendirilir. Zarif geri dönüş: nötr sıralamaya (başvuru tarihi) düşülür, işveren akışı kesilmez |
| **Yapan = hesap veren olmasın** (VB ↔ MS) | Modelin sahibi, doğrulamayı kendi yapmak ister | Ölçümü VB üretir, **adillik raporunu RU onaylar** (satır 4); itirazı MS karşılar |
| **Hassas veriye erişim** (VS ↔ RU) | VS veri sahibi olsa da denetim deposu risk verisidir | Denetim deposu erişimi yalnızca RU onayıyla (VS bu depoda onay yetkisi taşımaz) |
| **İşveren talebi vs hukuk** (ÜM/satış ↔ HK) | İşverenler kendi verisini eklemek ister | v1 dışı; HK dayanak sağlamadan roadmap'e girmez (satır 7, 8) |
| **İtiraz yükü** (AD) | İtiraz hacmi öngörülemez | AD'nin süre taahhüdü: ilk yanıt ≤ 5 iş günü; hacim eşik aşarsa MS'e bilgi (kural/ölçüt sorunu sinyali) |
| **RU'nun bağımsızlığı** | RU ürün hattına bağlıysa baskı altında kalır | RU raporlama hattı ürün organizasyonundan bağımsız (Risk Komitesi) |

**Yapmayacaklarımız ve nedeni.** Hiçbir satırda iki "A" koymayacağız (iki hesap verici = hesap veren yok). "Herkes sorumlu" demeyeceğiz. Model Sahibi'ni, yayın tarihinden sorumlu Ürün Müdürü yapmayacağız (çıkar çatışması). Risk ve Uyum'u ürün hattına bağlamayacağız.

**Varsayımlarımız.**

- Unvanlar bu şirkette var veya kolayca atanabilir; yoksa en az VS, MS, RU ve AD rolleri **kişi adıyla** atanmadan yayın yapılmaz.
- İlk yanıt süresi (5 iş günü) ve yükseltme süresi (48 saat) hedeftir; Hukuk ve AD kapasitesiyle teyit edilir.
- Risk Komitesi'nin (Genel Müdür/CTO) gerçekte toplanabildiği varsayılır; toplanamıyorsa yükseltme yolu belirsiz kalır ve bu bir açık risktir.
- Tek kişi birden fazla rolü üstlenebilir (küçük ekipte), ancak **aynı satırda hem MS hem ÜM** olamaz.
