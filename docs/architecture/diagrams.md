# Mimari diyagramlar

Kaynaklar Mermaid (`*.mmd`); GitHub'da aşağıdaki bloklar doğrudan çizilir. `*.svg` / `*.png` aynı diyagramların önceden çizilmiş halleridir.

> Not: C4 gösterimi (kişi / yazılım sistemi / konteyner, teknoloji, ilişki etiketi) korunmuş; Mermaid'in yerleşik `C4Context` söz dizimi okları ve etiketleri üst üste bindirdiği için `flowchart` ile çizilmiştir.

## 1. Sistem bağlamı (C4 Seviye 1)

![1. Sistem bağlamı (C4 Seviye 1)](01-context.png)

<details><summary>Mermaid kaynağı</summary>

```mermaid
flowchart TB
    classDef person fill:#08427b,stroke:#052e56,color:#fff
    classDef system fill:#1168bd,stroke:#0b4884,color:#fff
    classDef ext fill:#8a8a8a,stroke:#5e5e5e,color:#fff

    aday("<b>Aday</b><br/>[Kişi]<br/>CV yükler, başvurur;<br/>bilgilendirilir, itiraz edebilir"):::person
    ik("<b>İşveren İK Uzmanı</b><br/>[Kişi]<br/>İlan ve ölçüt girer, sıralı listeyi<br/>inceler; kararı KENDİSİ verir"):::person
    uyum("<b>Risk ve Uyum / KVKK</b><br/>[Kişi]<br/>Adillik ve gizlilik denetimi,<br/>olay yönetimi"):::person
    goz("<b>Veri Gözetmeni</b><br/>[Kişi]<br/>Sözlük, kalite eşikleri,<br/>referans veri"):::person

    sys["<b>Akıllı Ön Eleme</b><br/>[Yazılım sistemi - YENİ]<br/>Başvuruları ilan ölçütlerine göre sıralar,<br/>gerekçeli kısa özet üretir.<br/>Karar vermez, öneri sunar.<br/>AI Act: yüksek riskli sistem"]:::system

    core["<b>İşKöprüsü Çekirdek Platform</b><br/>[Yazılım sistemi - mevcut]<br/>İlan, başvuru, hesap ve davranış verisi"]:::ext
    llm["<b>Bulut LLM API</b><br/>[Dış sistem - veri işleyen]<br/>Yalnızca MASKELENMİŞ metin alır;<br/>sıfır saklama şartı"]:::ext
    mail["<b>E-posta / Bildirim Servisi</b><br/>[Dış sistem]<br/>Aday ve işveren bildirimleri"]:::ext

    aday -->|"CV yükler, başvurur"| core
    ik -->|"İlan ve ölçüt girer"| core
    core <-->|"Başvuru/ilan olayları ↔<br/>skor, gerekçe, özet (API)"| sys
    ik -->|"Sıralı listeyi görür,<br/>gerekirse geçersiz kılar"| sys
    aday -->|"Neden bu sonuç? / itiraz"| sys
    uyum -->|"Adillik raporu, olay, denetim"| sys
    goz -->|"Sözlük ve eşik yönetimi"| sys
    sys -->|"Maskelenmiş özet isteği (HTTPS)"| llm
    sys -->|"Aday bilgilendirme,<br/>itiraz yanıtı"| mail
```

</details>

## 2. Konteynerler (C4 Seviye 2)

![2. Konteynerler (C4 Seviye 2)](02-container.png)

<details><summary>Mermaid kaynağı</summary>

```mermaid
---
config:
  flowchart:
    nodeSpacing: 22
    rankSpacing: 38
---
flowchart TB
    classDef person fill:#08427b,stroke:#052e56,color:#fff
    classDef cont fill:#1168bd,stroke:#0b4884,color:#fff
    classDef db fill:#2b7fd1,stroke:#0b4884,color:#fff
    classDef restricted fill:#b9770e,stroke:#7e5109,color:#fff
    classDef ext fill:#8a8a8a,stroke:#5e5e5e,color:#fff
    classDef guard fill:#7d3c98,stroke:#512e5f,color:#fff

    core["<b>Çekirdek Platform</b><br/>[mevcut sistem]"]:::ext
    llm["<b>Bulut LLM API</b><br/>[dış sistem]"]:::ext
    ik("<b>İşveren İK Uzmanı</b>"):::person
    aday("<b>Aday</b>"):::person
    uyum("<b>Risk ve Uyum</b>"):::person

    subgraph SYS["Akıllı Ön Eleme — sistem sınırı"]
        subgraph HAT["Veri hattı"]
                ingest["<b>Alım Servisi</b><br/>[Python, kuyruk tüketicisi]<br/>CV/ilan olaylarını alır"]:::cont
            lake[("<b>Lakehouse</b><br/>[nesne depolama + tablo formatı]<br/>bronze → silver → gold<br/>zaman yolculuğu")]:::db
            parse["<b>Ayrıştırma ve Standartlaştırma</b><br/>[Python]<br/>alan çıkarır, MDM ile eşler"]:::cont
            mdm["<b>MDM / Referans Veri</b><br/>[servis]<br/>Aday, Okul, İşveren,<br/>Meslek, Beceri"]:::cont
        end
        subgraph KARAR["Karar ve açıklama"]
                score["<b>Uygunluk Skoru Servisi</b><br/>[Python, deterministik]<br/>ölçüt tabanlı; yasaklı<br/>öznitelik denetimi"]:::cont
            guard["<b>PII Guard</b> (bu depo)<br/>[Python, bağımlılıksız]<br/>maskele · kaldır ·<br/>ALLOW / REVIEW / BLOCK"]:::guard
            summ["<b>Özet Servisi</b><br/>[Python + LLM istemcisi]<br/>kanıt aralıklı özet;<br/>skoru değiştiremez"]:::cont
            declog[("<b>Karar Günlüğü</b><br/>[eklemeli depo]<br/>model/kural/veri/istem/<br/>LLM sürümü, geçersiz kılma")]:::db
            web["<b>İşveren Arayüzü</b><br/>[web]<br/>sıralı liste, ölçüt dökümü,<br/>Sıralama Dışı Adaylar"]:::cont
            portal["<b>Aday Portalı</b><br/>[web]<br/>düz dille neden, itiraz"]:::cont
        end
        subgraph YON["Yönetişim"]
                audit[("<b>Adillik Denetim Deposu</b><br/>[kısıtlı şema]<br/>gönüllü beyan: cinsiyet,<br/>yaş bandı, bölge")]:::restricted
            monitor["<b>İzleme ve Olay Servisi</b><br/>[Python + zamanlayıcı]<br/>PSI, adillik panosu,<br/>kalite metrikleri, kill switch"]:::cont
            catalog["<b>Katalog ve Soyağacı</b><br/>[OpenMetadata + OpenLineage]<br/>sözlük, sözleşmeler, soyağacı"]:::cont
        end
    end

    core -->|"başvuru olayı"| ingest
    ingest -->|"ham CV (bronze)"| lake
    lake --> parse
    parse <-->|"standartlaştırma"| mdm
    parse -->|"gold profil"| lake
    lake -->|"gold profil + ilan ölçütleri"| score
    lake -->|"metin parçaları"| guard
    guard -->|"yalnızca ALLOW/REVIEW"| summ
    summ -->|"istek (HTTPS)"| llm
    score -->|"skor + gerekçe"| declog
    summ -->|"özet + sürümler"| declog
    declog --> web
    declog --> portal
    ik --> web
    aday --> portal
    audit -->|"grup agregaları"| monitor
    declog -->|"seçilme oranları,<br/>geçersiz kılma"| monitor
    monitor -->|"alarm / rapor"| uyum
    portal -.->|"gönüllü beyan (ayrı ekran)"| audit
    declog -.->|"sürüm ve soyağacı olayları"| catalog
```

</details>

## 3. Veri akışı ve soyağacı

![3. Veri akışı ve soyağacı](03-dataflow-lineage.png)

<details><summary>Mermaid kaynağı</summary>

```mermaid
flowchart TB
    classDef zoneRaw fill:#fde8e8,stroke:#c0392b,color:#222
    classDef zoneClean fill:#e8f3fd,stroke:#2471a3,color:#222
    classDef zoneGold fill:#e9f7ec,stroke:#1e8449,color:#222
    classDef zoneRestricted fill:#fff4d6,stroke:#b9770e,color:#222
    classDef ext fill:#eee,stroke:#666,color:#222
    classDef gate fill:#f4ecf7,stroke:#7d3c98,color:#222

    A["Aday CV (PDF/DOCX)<br/>kaynak: Çekirdek Platform"]:::ext --> B1
    subgraph BRONZE["BRONZE · ham · erişim: Emanetçi (yalnızca servis hesabı)"]
        B1[("bronze.cv_dosya<br/>ham dosya, saklama: ilan+6 ay")]:::zoneRaw
    end
    B1 -->|"metin çıkarımı<br/>kalite kapısı Q1: parse başarı ≥ %95"| S1
    subgraph SILVER["SILVER · ayrıştırılmış · erişim: Veri Bilimci (maskeli görünüm)"]
        S1[("silver.cv_metin<br/>kişisel veri içerir")]:::zoneRaw
        S2[("silver.cv_alanlar<br/>ad, deneyim, okul, beceri")]:::zoneClean
    end
    S1 -->|"alan çıkarımı"| S2
    MDM["MDM: Okul · İşveren · Meslek · Beceri<br/>altın kayıtlar"]:::ext -.->|"standartlaştır<br/>kalite kapısı Q2: eşleşme ≥ %90"| S2
    S2 -->|"yasaklı öznitelik ayıklama:<br/>fotoğraf, doğum tarihi→yetişkin bayrağı,<br/>medeni durum, askerlik, cinsiyet"| G1
    subgraph GOLD["GOLD · veri ürünü · erişim: Skor Servisi, İşveren(kendi ilanı)"]
        G1[("gold.aday_yapilandirilmis_profil<br/>sözleşmeli; YZ kullanımı: izinli")]:::zoneGold
        G2[("gold.uygunluk_skoru<br/>ölçüt bazlı döküm + kanıt aralığı")]:::zoneGold
    end
    JOB["İlan ölçütleri<br/>zorunlu / tercih edilen<br/>ilan linter: genç ve dinamik gibi ifadeler"]:::ext --> G2
    G1 -->|"deterministik skorlama v-sürümlü"| G2
    S1 -->|"PII Guard"| PG{{"PII Guard kapısı<br/>maskele · kaldır · kalıntı denetimi"}}:::gate
    PG -->|"ALLOW / REVIEW"| LLM["Bulut LLM<br/>yalnızca maskeli metin<br/>sıfır saklama"]:::ext
    PG -->|"BLOCK"| Q["Gözetmen kuyruğu<br/>LLM'e gönderilmez"]:::gate
    LLM --> SUM[("gold.aday_ozeti<br/>kanıt aralıklı, çıktı filtreli")]:::zoneGold
    G2 --> LOG[("Karar Günlüğü<br/>sürümler + skor + özet + geçersiz kılma")]:::zoneGold
    SUM --> LOG
    LOG --> UI["İşveren Arayüzü<br/>Sıralı liste + Sıralama Dışı Adaylar"]:::ext
    LOG --> PORT["Aday Portalı<br/>düz dille neden + itiraz"]:::ext
    subgraph RESTRICTED["KISITLI · erişim: yalnızca Risk ve Uyum"]
        AUD[("audit.gonullu_beyan<br/>cinsiyet, yaş bandı, bölge")]:::zoneRestricted
    end
    A -.->|"ayrı yol, isteğe bağlı beyan"| AUD
    AUD --> MON["İzleme: grup bazlı seçilme oranı,<br/>DI ≥ 0,80 alarmı, PSI drift"]:::gate
    LOG --> MON
    MON -->|"alarm / kill switch"| UYUM["Risk ve Uyum · Model Sahibi"]:::ext
    UI -->|"işveren tıklaması, geçersiz kılma"| LOG
    LOG -.->|"24 ay, takma adlı"| MON
```

</details>
