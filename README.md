# İşKöprüsü · Akıllı Ön Eleme — Mimari + çalışan bileşen (İz B)

Ders: *Yapay Zeka için Veri Yönetişimi ve Etik Çerçeveler* (2026-27 Güz) · Vaka B · İz B (Mimari + çalışan bileşen)
Grup no: **yok (tek üyeli)** · Üye: **Uygar Keçeli – 221401023**

> **Tüm veriler SENTETİKTİR.** Gerçek kişi, gerçek işveren veya gizli işyeri materyali yoktur. Üretim yöntemi: [data/synthetic/README.md](data/synthetic/README.md).
> Bu depo hukuki danışmanlık değildir; hukuki dayanaklar (KVKK, AI Act) Hukuk tarafından teyit edilmelidir.

## Bu depoda ne var?

| Ne | Nerede |
|---|---|
| Mermaid diyagramları (C4 Seviye 1, Seviye 2, veri akışı + soyağacı) | [docs/architecture/](docs/architecture/diagrams.md) |
| Mimari Karar Kayıtları (5 ADR; bağlam / karar / alternatifler / sonuçlar + yönetişim etkisi) | [docs/adr/](docs/adr/) |
| ≤ 2 sayfalık mimari gerekçe | [docs/mimari-gerekce.md](docs/mimari-gerekce.md) |
| **Çalışan yönetişim bileşeni: `pii_guard`** (kişisel veri tespiti + maskeleme + "LLM'e gidebilir mi?" kapısı) | [pii_guard/](pii_guard/) |
| Bileşen ölçümü (hassas veri sızıntısı, tür başına P/R/F1, ad köküne göre eşit korunma) | [reports/](reports/) |
| Adillik simülasyonu (tıklama etiketi vs. ölçüt tabanlı skor) | [tools/fairness_demo.py](tools/fairness_demo.py), [reports/adillik_simulasyonu.md](reports/adillik_simulasyonu.md) |
| Genişletilmiş veri sözleşmesi örneği | [contracts/aday_yapilandirilmis_profil.yaml](contracts/aday_yapilandirilmis_profil.yaml) |
| **Yönetişim Dosyası** (kaynak + PDF; kapak bilgileri yonetisim-dosyasi/meta.json'da) | [yonetisim-dosyasi/](yonetisim-dosyasi/) |
| **Sunum slaytları** (9 slayt, konuşma notlarıyla; `pip install python-pptx pillow` sonrası `python sunum/build_sunum.py` ile yeniden üretilir) | [sunum/sunum.pptx](sunum/sunum.pptx) |
| Yönetişim Dosyası ↔ depo eşleşme tablosu | [docs/yonetisim-eslesme-tablosu.md](docs/yonetisim-eslesme-tablosu.md) |
| Yapay Zeka Kullanım Günlüğü | [docs/ai-kullanim-gunlugu.md](docs/ai-kullanim-gunlugu.md) |
| Ekip görev dağılımı (herkesin anlamlı commit'i için) | [docs/ekip-gorev-dagilimi.md](docs/ekip-gorev-dagilimi.md) |

## Çalıştırma (≈ 2 dakika)

Gereksinim: Python ≥ 3.10 (3.13 ile denendi). `pii_guard` yalnızca standart kütüphane kullanır; adillik simülasyonu için `pip install numpy`.

**En kısa yol (demo için bu yeterli):** proje klasöründe tek komut; testleri, canlı demoyu, ölçümü ve adillik simülasyonunu sırayla çalıştırır (yaklaşık 15 saniye), sonucu ekrana yazar ve önce/sonra HTML raporunu tarayıcıda açar. Raporlar repodaki `reports/` dosyalarını ezmez, `cikti/` klasörüne yazılır.

```powershell
python calistir.py
```

Adım adım çalıştırmak isterseniz:

```powershell
# 1) Testler (29 test; 3 tanesi "bilinen sınırlılık" olarak bilerek expectedFailure)
python -m unittest discover -s tests -t .

# 2) Canlı demo: sentetik CV üret, maskele, önce/sonra HTML raporu yaz
python -m pii_guard demo --n 2 --seed 5 --html cikti/demo.html

# 3) Tek bir metni maskele (stdout: temiz metin, stderr: ham değer içermeyen denetim kaydı)
python -m pii_guard mask --in ornek_cv.txt --mode placeholder

# 4) Ölçümü yeniden üret (taze sentetik test kümesi)
python tools/generate_synthetic_cvs.py --split test --n 600 --seed 33 --out data/synthetic/cv_test.jsonl
python -m pii_guard eval --data data/synthetic/cv_test.jsonl --out reports/degerlendirme_test

# 5) Adillik simülasyonu
python tools/fairness_demo.py --out reports/adillik_simulasyonu
```

Yönetişim Dosyası PDF'ini yeniden üretmek (kapak bilgileri `yonetisim-dosyasi/meta.json`'dadır; değiştirdikten sonra; `pip install markdown pymupdf`, Edge veya Chrome gerekir):

```powershell
python yonetisim-dosyasi/build.py
```

Windows Türkçe konsolunda (cp1254) çıktı UTF-8'e zorlanır; yine de bozuk karakter görürseniz `chcp 65001` deneyin.

## Bileşen nasıl çalışır?

```
CV metni ──► Detector ──► Span listesi (tür, kategori, politika)
                │  kişisel veri (kimlik/iletişim/ad)  → politika "mask"  → [TELEFON], [AD_SOYAD] …
                │  dolaylı hassas / özel nitelikli     → politika "drop"  → [KALDIRILDI]
                ▼
           Sanitizer ──► temiz metin + denetim kaydı (ham değer YOK) ──► kapı: ALLOW / ALLOW_WITH_REVIEW / BLOCK
                                                                     (BLOCK: temizlemeden sonra da kimlik/iletişim verisi kaldı → LLM'e gönderme)
```

- **Doğrulayıcılar** sahte pozitifi azaltır: TC kimlik no sağlama toplamı, IBAN mod-97, telefon biçimi.
- **Ad tespiti** tek bir kaynağa dayanmaz (ad sözlüğü + başlık satırı + etiket + unvan + imza + referans bloğu + ipucu sözcük). Neden: yalnızca ad sözlüğü kullanan taban çizgisi, sözlükte olmayan adlarda (örn. Ermenice, Kürtçe, Arapça kökenli) **hiç koruma sağlamıyor** — bu, yönetişim açısından bir adalet sorunudur (eşit korunma). `python -m pii_guard eval` her iki yapılandırmayı yan yana raporlar.
- **Takma ad modu** (`--mode pseudonym`): HMAC ile tutarlı takma ad üretir; anahtar `PII_GUARD_KEY` ortam değişkeninden gelir (kodda yoktur; demo anahtarı yalnızca test içindir).

## Ölçüm sonucu (özet) ve dürüst okuma kılavuzu

Taze sentetik test kümesi (600 CV; geliştirmede kullanılmadı): tür-duyarlı precision **1,000**, recall **0,997**; doğrudan tanımlayıcı sızıntısı **%0,29**.
Yalnızca ad sözlüğü kullanan taban çizgisinde ad sızıntısı **%83**.

**Bu rakamlar iyimserdir ve gerçek dünyada geçerli değildir:** veriyi ve kuralları aynı taraf yazdı; biçimler gerçek CV'lerden çok daha düzenli. Kaçıranlar yalnızca *serbest metinde, sözlükte olmayan, ipucu sözcüğü olmayan* adlar; gerçek CV'lerde bu sınıf çok daha büyüktür. Ayrıntı ve bilinen kör noktalar: [ADR-0003](docs/adr/0003-bulut-llm-oncesi-pii-guard.md), `tests/test_detector.py::KnownLimitations`.
Geliştirme sırasında bulunan hatalar (unvan zinciri, satır sınırını aşan telefon eşleşmesi, büyük/küçük harf duyarsız ad yakalama) ve nasıl fark edildikleri günlükte: [docs/ai-kullanim-gunlugu.md](docs/ai-kullanim-gunlugu.md).

## Depo yapısı

```
pii_guard/        bileşen (lexicon, validators, detector, sanitizer, report, evaluate, __main__)
tools/            sentetik veri üretici, adillik simülasyonu
tests/            unittest (29 test)
data/synthetic/   sentetik CV'ler (dev / test) + yöntem açıklaması
reports/          ölçüm çıktıları
docs/             mimari, ADR'ler, gerekçe, günlük, eşleşme tablosu
contracts/        genişletilmiş veri sözleşmesi
yonetisim-dosyasi/  Yönetişim Dosyası kaynağı (bolumler/*.md), build.py, meta.json, üretilen PDF
```
