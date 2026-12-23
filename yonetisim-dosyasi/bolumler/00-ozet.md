## Yönetici özeti {.unnumbered}

İşKöprüsü'nün "Akıllı Ön Eleme" ürünü ~4 milyon özgeçmişi ilan ölçütlerine göre sıralıyor ve bulut LLM ile 5 cümlelik özet üretiyor. Bu, **AI Act Annex III 4(a) kapsamında yüksek riskli** bir sistemdir ve ürün taslağı (geçmiş tıklamalarla öğrenen skor, ilk 50 + "daha düşük uygunluk" etiketi, "tarafsız" sloganı, davranış verisi) mevcut haliyle hem KVKK hem adillik açısından savunulamaz. Bu dosya, 3 aylık takvim içinde **güvenle yayınlanabilir bir sürümün** yönetişim tasarımını verir. Beş temel karar:

1. **Etiket tıklama değil, ölçüt kapsamasıdır.** Skor, işverenin tanımladığı zorunlu/tercih edilen niteliklerle profilin örtüşmesidir; deterministik, gerekçeli, sürümlüdür. Sentetik simülasyonda tıklamayla eğitilmiş model, cinsiyet sütunu olmasa bile kadın/erkek seçilme oranını **0,26**'ya düşürdü (eşik 0,80); ölçüt tabanlı skor **0,94** verdi (Bölüm 7).
2. **Lakehouse + beş varlıklı MDM**; her gold tablosunun sözleşmesi, sahibi ve soyağacı var (Bölüm 2–4).
3. **Buluta giden her metin önce PII Guard'dan geçer**: kişisel veri maskelenir, özel nitelikli/dolaylı hassas alan kaldırılır, kalıntı varsa gönderim engellenir. Bu, **çalışan ve ölçülmüş bileşenimizdir** (Bölüm 6, `pii_guard/`).
4. **İnsan gözetimi iş akışının içindedir**: sıralama öneridir; "Sıralama Dışı Adaylar" eşit erişimle görünür; itiraz insan incelemesine gider; Model Sahibi'nin kill switch yetkisi vardır (Bölüm 5, 8).
5. **Hassas nitelikler yalnızca ayrı, kısıtlı bir denetim deposunda** durur; model ve işveren göremez (Bölüm 6, 7).

**Bilerek yapmadıklarımız:** fotoğraf/yaş/medeni durum/askerlik/okul adı/davranış verisinden skor türetmek; işveren verisini v1'e almak; otomatik red eşiği; özel nitelikli veri toplamak; "tarafsız" iddiası. Her bölümün sonunda *yapmayacaklarımız* ve *varsayımlarımız* listelenir. Sayısal sonuçların tamamı **sentetik veriye** dayanır ve mekanizmayı gösterir, gerçek dünya performansı iddiası değildir.
