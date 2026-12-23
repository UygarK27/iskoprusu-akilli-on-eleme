# ADR-0002: "Etiket" = ölçüt tabanlı uygunluk skoru; geçmiş tıklamalar model hedefi DEĞİLDİR

- **Durum:** Kabul edildi (v1)
- **Karar sahipleri:** Model Sahibi (YZ Ürün Lideri), Risk ve Uyum
- **İlgili bölümler:** Yönetişim Dosyası Bölüm 1, 7, 8

## Bağlam
Elde "geçmiş işveren tıklamaları" var; ilk akla gelen çözüm: tıklamayı tahmin eden bir model. Ancak tıklama "bu aday ilan için uygundur" demek değildir:
işveren davranışı yanlılık taşıyabilir, yalnızca gösterilen adaylar tıklanabilir (konum/geri besleme etkisi), "tıklamama" = elendi mi, görmedi mi belirsiz,
işverenler birbirinden farklı çalışır. Ayrıca AI Act md. 10 eğitim verisinde yanlılık incelemesi ister.

## Karar
1. **Hedef/etiket**, işverenin tanımladığı **zorunlu / tercih edilen nitelikler** ile profil arasındaki *kapsama* derecesidir ("Başvuru-İlan Uygunluk Skoru"). Skor deterministik, sürümlü kural setiyle hesaplanır; her kriter için kanıt aralığı (metindeki yer) saklanır.
2. **Skor öznitelikleri:** deneyim süresi (yıl), beceri/sertifika eşleşmesi, zorunlu nitelik karşılama. **Skor özniteliği OLMAYANLAR:** fotoğraf, doğum tarihi/yaş, cinsiyet, medeni durum, askerlik, uyruk, okul adı/kademesi, şirket adı, ilçe, kariyer boşluğu, platform davranış verisi.
3. **Tıklamalar** yalnızca *izleme ve denetim* amaçlıdır (24 ay, takma adlı; adillik ve geçersiz kılma analizi).
4. **İlan linter'ı:** "genç ve dinamik", "askerliğini tamamlamış" gibi ifadeler kaynakta yakalanır; işveren düzeltmeden ilan yayımlanmaz. Ölçüt, kaynakta yasaklı bir vekil içeriyorsa skor onu kullanmaz.
5. **Bağımsız altın küme:** insan panelinin kör (cinsiyet/yaş/ad gizli) değerlendirdiği örnek küme; Cohen kappa ≥ 0,70 şartı; model sürümleri bununla karşılaştırılır.

## Değerlendirilen alternatifler
| Alternatif | Sorun |
|---|---|
| Tıklama/davet tahmini (CTR modeli) | Geçmiş yanlılığı yeniden üretir. Simülasyonda (`tools/fairness_demo.py`) cinsiyet ve yaş sütunu olmasa bile kadın/erkek seçilme oranı 0,26'ya düştü (4/5 kuralı eşiği 0,80). |
| Tıklama + "adalet kısıtı" sonradan | Etiket hatalıysa kısıt yalnızca semptomu örter; hangi hakkın korunduğu belirsiz kalır. |
| Tamamen LLM ile puanlama | Açıklanamaz, istem enjeksiyonuna açık, sürüm değişince sonuç değişir; AI Act md. 13/14 gereği insan gözetimi zorlaşır. |
| Yalnızca "gizli" cinsiyet/yaş sütununu çıkarmak | "Körlük adalet değildir": askerlik beyanı, mezuniyet yılı, kariyer boşluğu vekil olarak aynı bilgiyi taşır. |

## Sonuçlar
- **+** Simülasyonda ölçüt tabanlı skor: DI(cinsiyet) 0,94, DI(yaş) 0,97, fırsat eşitliği farkı ≈ 0 (naif model: 0,26 / 0,16 / −0,27). *Sentetik mekanizma gösterimidir; gerçek veri ölçümü değildir.*
- **+** Her sıralama gerekçelendirilebilir; itiraz hakkı (KVKK md. 11/g, AI Act md. 86) somut kanıtla yanıtlanır.
- **−** Ölçüt kalitesi işveren ilanına bağlı: kötü yazılmış ilan, kötü skor. → ilan linter'ı + ölçüt şablonları.
- **−** "Gerçek performans" daha zor ölçülür; bağımsız altın küme ve kör panel maliyeti oluşur (Risk ve Uyum bütçesi).
