## Eğitim verisi, etiketleme ve yanlılık

**7.1 Etiket nedir ve nasıl yanlış olur?** Taslak etiket "işveren bu adaya tıkladı/davet etti"dir; bizim etiketimiz **ilana uygunluk skorudur**: işverenin yazdığı zorunlu/tercih edilen niteliklerin profil tarafından karşılanma derecesi (ADR-0002). Fark kritiktir: model *neyi* tahmin ediyorsa onu öğrenir; tıklamayı tahmin eden model "uygun adayı" değil "geçmişte tıklanan adayı" öğrenir.

| Etiket hatası (tıklama etiketi) | Örnek | Etki | Önlem |
|---|---|---|---|
| Geçmiş işveren yanlılığı | Aynı beceride kadın adaylara daha az tıklama | Model yanlılığı "öğrenir" ve ölçekler | Tıklama hedef değil; yalnızca izleme |
| Konum/geri besleme etkisi | Yalnızca üstteki 50 aday görünür → tıklanır | Sıralama kendini doğrular | Kör ilk görünüm, "Sıralama Dışı" listesi, gölge mod |
| Belirsiz negatif | Tıklamadı = elendi mi, görmedi mi? | Gürültülü/sansürlü etiket | Etiket olarak kullanılmaz |
| İşveren heterojenliği | İşveren A katı, B gevşek | Ortalama davranış hiçbirini temsil etmez | Ölçüt işveren bazlı ve açık |
| İlan dili | "Genç ve dinamik" ölçütü | Yaş ayrımcılığı etikete gömülür | İlan linter'ı |
| **Bizim etiketimizin hataları** | Ölçüt yanlış yazılmış; ayrıştırma hatası; zorunlu/tercih ayrımı belirsiz | Yanlış sıralama | Bağımsız **kör panel altın küme** (cinsiyet/yaş/ad gizli), κ ≥ 0,70; kriter bazlı kanıt aralığı; M2 |

**7.2 Temsil ve örnekleme.** (i) 4 M CV sektör, bölge ve dil bakımından dengesizdir; İngilizce CV, yurtdışı eğitim, engelli aday, kariyer arası verenler az temsil edilebilir → altın küme **tabakalı** örneklenir. (ii) Gönüllü beyan **seçilim yanlılığına** açıktır (beyan edenler temsilî olmayabilir): raporlarda yanıt oranı ve belirsizlik verilir. (iii) Kesişimsel gruplar (örn. 45+ kadın) tekil kırılımlardan farklı sonuç verebilir; her hücrede n ≥ 30 şartıyla raporlanır, daha küçükler bastırılır ve "ölçülemedi" yazılır. (iv) Gruplar yalnızca **ölçüm içindir**; kişi hakkında çıkarım (tahmini cinsiyet/köken) yapılmaz.

**7.3 Vekil değişkenler.** "Cinsiyet sütununu silmek" adalet değildir: aynı bilgiyi taşıyan alanlar kalır.

| Alan | Neyin vekili | Karar |
|---|---|---|
| Askerlik durumu | Cinsiyet (erkek) | **Kullanma**; LLM'e giderken kaldır |
| Mezuniyet yılı / doğum tarihi | Yaş | **Kullanma**; yalnızca *deneyim süresi* ve yetişkin bayrağı |
| Fotoğraf | Cinsiyet, yaş, köken, engel | **Kullanma, saklama dışı** |
| Ad-soyad | Cinsiyet, etnik köken | Maskele; ilk görünüm kör |
| Okul adı/kademesi | Sosyoekonomik durum | Skor özniteliği değil; yalnızca MDM/doğrulama |
| İlçe/adres | Sosyoekonomik durum, köken | Kullanma |
| Kariyer boşluğu | Cinsiyet (bakım), sağlık | **Kullanma**; eksik = "bilinmiyor" |
| Platform davranışı (saat, cihaz, hız) | Sosyoekonomik, yaş | **Kullanma** |
| İlan: "genç ve dinamik", "askerliğini tamamlamış" | Yaş, cinsiyet | Linter ile kaynakta engelle |

**7.4 Adillik metriği seçimi.** Tüm adillik tanımları aynı anda sağlanamaz (temel oranlar farklıysa demografik eşitlik, eşitlenmiş olasılık ve kalibrasyon çelişir). Bağlama göre seçtik: ürünün zararı, **nitelikli bir adayın listeye girememesi**dir. Bu nedenle ana metrik **fırsat eşitliği**: gerçekten nitelikli adaylar (altın kümede) için ilk-N'ye girme oranının gruplar arası farkı (alarm: |fark| > 0,05). Tamamlayıcı metrik **dengesiz etki oranı** (en düşük/en yüksek seçilme oranı; "4/5 kuralı" gibi eşik: alarm < 0,80), çünkü altın küme gecikmeli ve küçükken izlenebilir tek göstergedir. Gerekçe: yalnızca demografik eşitlik, gruplar arasında gerçek nitelik farkı varsa yanıltabilir; yalnızca fırsat eşitliği ise altın kümeye bağımlıdır. Hepsi **kesişimsel** (cinsiyet × yaş bandı) ve **n ≥ 30** koşuluyla raporlanır; belirsizlik aralığıyla birlikte sunulur. Skor, hukuki "ayrımcılık yok" garantisi değil, **izlenebilir bir risk göstergesidir**.

**7.5 Simülasyon: tıklama etiketi mi, ölçüt skoru mu?** (`tools/fairness_demo.py`, sentetik; gruplar arasında gerçek beceri farkı **yoktur**; geçmiş işveren yanlılığı bilerek enjekte edildi: kadınlara −0,7, 45+ yaşa −0,9 logit.) Naif model cinsiyet/yaş sütunu **olmadan**, yalnızca vekillerle (askerlik beyanı, mezuniyet bandı, kariyer boşluğu, okul kademesi) eğitildi.

| Sıralayıcı (ilk 50 / 1000 başvuru) | Kadın | Erkek | DI cinsiyet | DI yaş | Fırsat eşitliği farkı (K−E) | Kesişimsel min/max |
|---|---|---|---|---|---|---|
| A · tıklamayla eğitilmiş (naif) | 0,021 | 0,080 | **0,26** | **0,16** | −0,27 | 0,04 |
| B · ölçüt tabanlı skor | 0,049 | 0,051 | **0,94** | **0,97** | −0,00 | 0,86 |
| Referans · gerçek beceri (gözlenemez) | 0,050 | 0,050 | 1,01 | 0,95 | +0,02 | 0,89 |

*Okuma:* (1) Yanlılık, korunan sütun olmadan da vekiller üzerinden sızar (askerlik beyanı katsayısı +0,54, 45+ mezuniyet −0,79). (2) Ölçüt tabanlı skor gerçek beceriyle sıralamaya yakın sonuç verir. (3) *Geri besleme turlarında* (yeniden eğitim yalnızca gösterilenlerin tıklamasıyla) DI cinsiyet 0,31 → 0,25, DI yaş 0,15 → 0,22: bu kaba kurguda yanlılık **büyümedi ama düzelmedi**, seviye korundu; "kendi kendini düzeltir" iddiası desteklenmez. (4) Bu bir **mekanizma gösterimidir**: yanlılık büyüklüğü, vekil mükemmelliği (askerlik beyanı erkeklerin %85'inde) ve tek tohum tahmindir; gerçek veriyle değil, **yönle** ilgilidir.

**7.6 Önlemler.** İlan linter'ı; ölçüt tabanlı skor; yasaklı vekil denetimi (M6); kör ilk görünüm; bağımsız altın küme ve kör panel; işveren geçersiz kılma analizi (belirli bir gruba karşı sistematik mi?); kesişimsel raporlama; **yeniden eğitim/kural değişikliği kapısı:** adillik testi geçmeden ve yeni model kartı onaylanmadan yayın yok. Yanlılık bulunursa: önce kaynak (ilan, ölçüt, vekil), sonra skor; "sonradan eşitleme" son çaredir.

**Yapmayacaklarımız ve nedeni.** Tıklamayla eğitmeyeceğiz (yanlılığı öğrenir). Adaleti tek bir sayıya indirgemeyeceğiz (çelişen tanımlar). Aday hakkında cinsiyet/köken **tahmin etmeyeceğiz** (denetim, ayrı bir gizlilik ihlaline dönüşür). Sütunu silip "tarafsız" demeyeceğiz. Küçük gruplarda rakam uydurmayacağız (n < 30 bastırılır).

**Varsayımlarımız.**

- İşverenlerin ilanları linter'dan geçirmeyi kabul edeceği varsayılır; kabul etmezse ilan yayınlanmaz (ticari risk, bilinçli tercih).
- Bağımsız kör panelin kurulabilmesi için Risk ve Uyum bütçesi ve gönüllü İK uzmanı panelidir; panel yoksa DI/fırsat eşitliği metrikleri altın küme olmadan yalnızca DI ile izlenir ve bu **zayıf bir garantidir**.
- Gönüllü beyan oranı yeterli olur (≥ ~%30 varsayımı); düşükse grup bazlı ölçümler geniş belirsizlik taşır ve raporlarda öyle yazılır.
- Simülasyondaki sayılar (−0,7/−0,9 logit, %85 vekil) gerçek işveren davranışı hakkında **kanıt değildir**.
