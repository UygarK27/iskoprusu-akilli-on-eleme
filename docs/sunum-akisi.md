# Slaytlar ve demo kılavuzu

Bu projede **canlı konuşma yapılmayacak**: slaytlar teslim edilen bir materyaldir ve konuşma notları her slaytın *notlar* bölümündedir (okuyucu notu olarak yazıldı). Demo, derste isteyen bir gönüllü tarafından hocaya gösterilir; bu yüzden demonun **tek komutla, hatasız** çalışması esastır.

**Slaytlar:** [`sunum/sunum.pptx`](../sunum/sunum.pptx), 9 slayt (kapak + 8 konu). PowerPoint'e ek olarak LibreOffice Impress'te de açılıp kontrol edildi (bkz. YZ günlüğü, kayıt 16). Yeniden üretmek için: `pip install python-pptx pillow` ve `python sunum/build_sunum.py`.

## Slayt özeti

| # | (konuşulsaydı) | Slayt | Tek cümlelik mesaj | Kanıt/ekran |
|---|---|---|---|---|
| 1 | 0:50 | **Problem ve risk sınıfı** | "Bu bir CV sıralama sistemi; AI Act'te yüksek riskli, çünkü insanların iş bulma şansını etkiliyor." | Bölüm 1 tablosu: Annex III 4(a), profilleme ⇒ Art. 6(3) yok |
| 2 | 1:00 | **Taslak üründeki 4 sorun → kararımız** | "Tıklamayla öğrenen skor, 'daha düşük uygunluk' etiketi, 'tarafsız' sloganı ve 'genç ve dinamik' ilanlar; hepsine bir karar verdik." | Bölüm 1.4 tablosu |
| 3 | 0:50 | **Mimari** | "Lakehouse + beş varlıklı MDM; her kararın hangi veri sürümüne dayandığı zaman yolculuğuyla görülür." | Ek-A Diyagram 2 (konteyner) |
| 4 | 0:40 | **Kalite ve üstveri** | "Üç boyut: doğruluk, tutarlılık, bütünlük; kalite aynı zamanda adillik sorunu. Sözlük + 8 alanlı veri sözleşmesi." | Bölüm 3 M4; Bölüm 4.2 |
| 5 | 0:40 | **Sahiplik/RACI** | "Her satırda tek 'A'; modeli yapan ≠ hesap veren; kill switch yetkisi Model Sahibi'nde." | Bölüm 5.2–5.3 |
| 6 | **2:00** | **CANLI DEMO: PII Guard** | "Buluta giden her metin bu kapıdan geçer." | Aşağıdaki demo betiği |
| 7 | 1:00 | **Adillik simülasyonu** | "Cinsiyet sütunu yokken bile tıklamayla eğitilmiş model 0,26'ya düşürüyor; ölçüt tabanlı skor 0,94." | Bölüm 7.5 tablosu |
| 8 | 0:40 | **Kapılar, riskler, yapmayacaklarımız** | "Takvim baskısına karşı 10 yayın kapısı; sayıların tamamı sentetik, gerçek performans iddia etmiyoruz." | Sonuç bölümü |

## Demo (gönüllü için, yaklaşık 2 dakika)

Gereksinim: Python ≥ 3.10. Proje klasöründe PowerShell açın:

```powershell
python calistir.py
```

Bu komut sırayla: (1) 29 testi çalıştırır, (2) bir sentetik CV'yi buluta gitmeden önce maskeleyip önce/sonra gösterir ve `cikti/demo.html` raporunu tarayıcıda açar, (3) 600 CV'lik test kümesinde ölçüm yapar, (4) adillik simülasyonunu çalıştırır (`numpy` kuruluysa; değilse bu adım nazikçe atlanır). Her adımın sonunda TAMAM/HATA özeti yazılır.

**Ne görülmeli:**
1. **Girdi CV:** ad, telefon, e-posta, GitHub, medeni durum, uyruk. Hiçbiri buluta gitmemeli.
2. **LLM'e giden metin:** `[AD_SOYAD]`, `[TELEFON]`, `[EPOSTA]`; medeni durum ve uyruk satırları `[KALDIRILDI]`. Kapı kararı `ALLOW_WITH_REVIEW`: özel/dolaylı hassas içerik bulundu ve kaldırıldı, olay günlüğe yazıldı.
3. **Ölçüm:** tam dedektör ile *yalnızca ad sözlüğü* taban çizgisi yan yana; taban çizgisi Türkçe dışı kökenli adlarda 0,00 yakalıyor (eşit olmayan koruma).
4. **Dürüstlük:** sayılar iyimser (veriyi ve kuralları aynı taraf yazdı); test kümesinde bile sızıntı hedefi (0) karşılanmadı. Bilinen sınırlılıklar `tests/` içinde `expectedFailure` olarak belgeli.

**Yedek plan:** Bir şey çalışmazsa depoda önceden üretilmiş `reports/demo.html` ve `reports/degerlendirme_test.md` açılabilir.

## Olası sorular ve kısa cevap notları (hoca sorarsa)

1. **Neden tıklama etiketi kullanmadınız?** Tıklama "uygun" değil "geçmişte tıklanan"dır; işveren yanlılığını ve konum etkisini öğrenir. Simülasyon: DI 0,26 → 0,94 (sentetik).
2. **Cinsiyet sütununu silmek yetmez mi?** Hayır: askerlik beyanı, mezuniyet yılı, kariyer boşluğu vekildir; model katsayılarında görüldü.
3. **Maskeleme anonimleştirme midir?** Hayır. Maskelenmiş CV hâlâ kişisel veri olabilir (okul + yıl + şirket birleşimi); bu yüzden sözleşme/aktarım yükümlülükleri sürüyor.
4. **Sonuçlar neden bu kadar iyi?** İyimser: veri ve kuralları biz yazdık, düzenli biçimler. Dev'de 1,000 çıkması bir uyarıydı; test kümesinde bile kaçanlar var (14 ad). Gerçek örneklemle yeniden ölçülmeden yayın yok (G2).
5. **DI 0,80 neden?** "Dörtte beş" kuralı (EEOC) yaygın alarm eşiğidir; tek başına hukuki garanti değildir; fırsat eşitliği ile birlikte okuruz.
6. **KVKK md. 11/g bu sistemi kapsar mı?** İşveren kararı insan verdiği için "münhasıran otomatik" olup olmadığı tartışmalıdır; biz iyi uygulama olarak itiraz yolu sunuyoruz; Hukuk teyit eder.
7. **Kill switch'i kim kullanır?** Model Sahibi (RACI satır 5); Ürün Müdürü veto edemez; nötr sıralamaya zarif geri dönüş.
8. **Neden LLM kullanıyorsunuz, skor LLM değil mi?** Skor deterministik ve gerekçeli; LLM yalnızca kanıt aralıklı özet. Özet skorun gerekçesi değildir.
9. **Gönüllü beyan neden ayrı depoda?** Adilliği ölçmek için gerekli, ama model ve işveren görmemeli (amaç sınırlaması); açık rıza, agrega sorgu, n ≥ 30.
10. **Okul adını neden kullanmadınız?** Sosyoekonomik vekil; MDM'de yalnızca doğrulama/kalite için.
11. **Bulut LLM'e veri göndermek KVKK'ya uygun mu?** Maskeleme + DPA + sıfır saklama + md. 9 aktarım dayanağı şartıyla; Hukuk onayı olmadan yayın yok (G1).
12. **Bu kodun hangi satırını siz yazdınız?** Dürüst cevap: kodun büyük bölümünü Claude üretti; ben inceledim, ve şu testi/ADR'yi şöyle genişlettim (commit geçmişine ve YZ günlüğüne bakın).
