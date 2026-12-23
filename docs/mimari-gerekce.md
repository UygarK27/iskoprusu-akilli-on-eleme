# Mimari gerekçe (≤ 2 sayfa)

**Sorun.** İşKöprüsü ~4 milyon özgeçmişi ve 25 bin işvereni olan bir işe alım platformu; "Akıllı Ön Eleme" başvuruları sıralıyor ve LLM ile 5 cümlelik özet üretiyor.
Bu, AI Act Annex III 4(a) kapsamında **yüksek riskli** bir sistemdir (aday ayıklama/sıralama; profilleme olduğu için Art. 6(3) istisnası yok). Mimari, bu riskleri *tasarımla* azaltmak için kuruldu;
yönetişim önlemleri belgede değil, veri yolunun kendisinde yer alıyor.

**Beş ana karar** (ayrıntı: `docs/adr/`):

1. **Lakehouse + beş varlıklı MDM** (ADR-0001). Yapısız CV'ler, ayrıştırılmış alanlar ve sözleşmeli veri ürünleri tek depoda katmanlandı (bronze/silver/gold). Zaman yolculuğu, "bu aday hangi veri ve kural sürümüyle sıralandı?" sorusunu yanıtlar (AI Act md. 12). MDM, "İTÜ / Istanbul Teknik Üni." gürültüsünü kaynağında çözer. Ayrı DWH ve aday gömme/vektör veritabanı v1'de bilinçli olarak yok.
2. **Etiket = ölçüt tabanlı uygunluk skoru; tıklamalar hedef değil** (ADR-0002). Geçmiş tıklamalar işveren yanlılığı ve konum etkisi taşır. Sentetik simülasyonda cinsiyet/yaş sütunu olmadan bile naif tıklama modeli kadın/erkek seçilme oranını **0,26**'ya (eşik 0,80) düşürdü; ölçüt tabanlı skor 0,94 verdi. Skor deterministik ve gerekçelidir; LLM puanlamaz.
3. **Bulut LLM'e giden her metin PII Guard'dan geçer** (ADR-0003; çalışan bileşen). Kişisel veri maskelenir, özel nitelikli/dolaylı hassas alan *kaldırılır*, temizlenmiş metin yeniden taranır; kalıntı varsa gönderim **BLOCK**. Özet, skoru değiştiremez; CV metni güvenilmeyen girdidir.
4. **İnsan gözetimi iş akışının içinde** (ADR-0004). Sıralama öneridir; "daha düşük uygunluk" etiketi kaldırıldı, yerine eşit erişimli "Sıralama Dışı Adaylar" geldi; aday itirazı insan incelemesine gider; Model Sahibi'nin kill switch yetkisi vardır; "tarafsız" sloganı kaldırıldı.
5. **Hassas nitelikler ayrı, kısıtlı denetim deposunda** (ADR-0005). Adilliği ölçmek için cinsiyet/yaş bandı/bölge gerekir; model ve işveren bunları asla görmez. Gönüllü beyan, agrega (n ≥ 30) sorgu, amaç sınırlaması.

**Bileşen seçimi: neden `pii_guard`?** Dersin bu aşamasındaki en somut, sınanabilir kontrol; hem KVKK (md. 4, 6, 9, 12) hem AI Act veri yönetişimi (md. 10) hem ürün kısıtı (3 ay) açısından en yüksek getirili tek bileşen. Bileşen bir "mekanizma" değil **ölçülen** bir kontrol: tür başına P/R/F1,
sızıntı oranı ve ad köküne göre eşit korunma raporlanır. Ölçümlerin iyimser olduğu (veriyi ve kuralları aynı taraf yazdı) açıkça belirtilir.

**Bilerek yapmadıklarımız.** Fotoğraf, yaş/doğum tarihi, medeni durum, askerlik, okul/şirket adı ve davranış verisinden skor türetmedik; işverenlerin kendi verisini v1'e almadık; aday gömmeleri kurmadık;
otomatik red eşiği koymadık; adayların etnik kökenini/dinini/sağlığını toplamadık.

**Takaslar ve açık riskler.** (a) Ölçüt kalitesi ilan kalitesine bağlı (ilan linter'ı ile hafifletilir). (b) Kural tabanlı PII tespiti serbest metindeki sözlük dışı adları kaçırır; kalıntı denetimi ve kanarya testleriyle izlenir, v2'de makine öğrenmeli tespit değerlendirilir.
(c) Gönüllü beyan seçilim yanlılığı taşır; adillik raporları yanıt oranıyla birlikte okunur. (d) AI Act Annex III yükümlülük tarihleri (Dijital Omnibus, Reg. (AB) 2026/1744 md. 113: Annex III için 2 Aralık 2027; EUR-Lex'ten doğrulandı); mimari tarihten bağımsız olarak şimdi uyumlu tasarlandı.
