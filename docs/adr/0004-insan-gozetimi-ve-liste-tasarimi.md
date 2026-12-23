# ADR-0004: İnsan gözetimi, "Sıralama Dışı Adaylar" listesi ve itiraz yolu

- **Durum:** Kabul edildi (v1)
- **Karar sahipleri:** Model Sahibi, Ürün Müdürü (tasarım), Risk ve Uyum
- **İlgili bölümler:** Yönetişim Dosyası Bölüm 1, 5, 8

## Bağlam
Taslak ürün: ilk 50 aday gösterilir, gerisi "daha düşük uygunluk" etiketiyle sunulur; pazarlama sloganı "yapay zeka ile tarafsız işe alım". Bu tasarım otomasyon yanlılığını (işverenin
sıralamaya aşırı güvenmesi), konum etkisini ve "tarafsızlık" konusunda yanıltıcı bir vaadi içerir. Sistem AI Act Annex III 4(a) (işe alımda aday ayıklama/sıralama) kapsamında yüksek risklidir;
profilleme yaptığı için Art. 6(3) istisnası uygulanamaz. İşverenler **deployer**'dır: Art. 26(7) çalışan temsilcilerini/etkilenenleri bilgilendirme, 26(11) etkilenen kişiye bilgi verme yükümlülükleri vardır.

## Karar
1. Sıralı liste **öneridir**; sistem hiçbir adayı otomatik reddetmez. Eleme eylemi yalnızca işveren kullanıcıdan gelir ve günlüğe "kim/ne zaman/geçersiz kılma" olarak yazılır.
2. "Daha düşük uygunluk" etiketi **kaldırılır**; ikinci liste **"Sıralama Dışı Adaylar"** adıyla, eşit erişimle ve "bu adaylar hakkında sistem bir değerlendirme sunmaz" notuyla gösterilir. Skorların yanında **belirsizlik aralığı** ve ölçüt dökümü yer alır; ilk görünüm **kör** (ad/fotoğraf/yaş ima eden alan yok).
3. **Aday bilgilendirmesi ve itiraz:** başvuru anında YZ kullanımı bildirilir (aydınlatma metni); aday "Neden bu sonuç?" ile düz dille 2–3 gerekçe görür; itiraz bir **insan incelemesi** kuyruğuna düşer, süre taahhüdü vardır. (KVKK md. 11/g; AI Act md. 13, 86)
4. **Kill switch:** Model Sahibi, adillik alarmı/olay durumunda skoru kapatabilir; sistem **zarif geri dönüşle** nötr sıralamaya (başvuru tarihi) döner. Karar yetkisi RACI'de Model Sahibi'ndedir; ürün baskısı yetkiyi aşamaz.
5. **Pazarlama dili:** "tarafsız" iddiası kaldırılır; yerine ölçülen, doğrulanabilir ifadeler ("her sıralamanın gerekçesi görülebilir; adillik düzenli denetlenir"). İddia, ölçülmeyen bir özelliği vaat etmemelidir.
6. **Kademeli yayın:** gölge mod (kararı etkilemeden izle) → pilot (az işveren, insan paneli yan yana) → genel; her geçişin adillik/kalite eşiği ve imza sahibi vardır.

## Değerlendirilen alternatifler
| Alternatif | Sorun |
|---|---|
| İlk 50 + "düşük uygunluk" etiketi (taslak) | Etiketleme etkisi, otomasyon yanlılığı; görünürlük farkı geri besleme döngüsü yaratır (simülasyon: tek başına yanlılığı kendiliğinden düzeltmedi, seviyeyi sürdürdü). |
| Sıralamayı tamamen gizleyip rastgele göstermek | İşveren değeri yok; ürün amacıyla çelişir. |
| Tam otomatik eleme (eşik altı red) | Annex III yükümlülüklerini en ağır kılan, GDPR md. 22 mantığıyla yalnızca otomatik karar riski; KVKK md. 11/g itirazı; ürün sorumluluğu. |

## Sonuçlar
- **+** İnsan gözetimi (md. 14) iş akışında somutlanır; hesap verebilirlik günlükte.
- **+** Aday haklarına (bilgilenme, itiraz) işleyen bir yol.
- **−** İşverenler için ek tıklama/sürtünme; ürün ekibiyle (Ürün Müdürü) çıkar çatışması beklenir → karar yetkisi Model Sahibi'nde.
- **−** İnsan incelemesi kapasite ister (Aday Destek Lideri).
