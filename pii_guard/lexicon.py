"""Sözlükler ve Türkçe yazım yardımcıları.

Bilinçli tasarım notu (bkz. docs/adr/0003): Ad sözlüğü (gazetteer) yalnızca "en yaygın
Türkçe ad" listesini içerir. Başka kökenden adlar bu listede YOKTUR; bu yüzden tespitin
bağlam kurallarına (başlık satırı, etiket, unvan) de dayanması gerekir ve değerlendirme
raporu ad kökenine göre ayrı ayrı raporlanır. Maskeleme başarımının gruplar arasında
eşit olmaması da bir adillik sorunudur.
"""

_TR_FOLD = str.maketrans({"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u",
                          "â": "a", "î": "i", "û": "u"})


def tr_lower(s: str) -> str:
    """Türkçe'ye duyarlı küçük harfe çevirme (İ -> i, I -> ı)."""
    return s.replace("İ", "i").replace("I", "ı").lower()


def fold(s: str) -> str:
    """Büyük/küçük harf ve Türkçe karakter farkını yok sayan karşılaştırma anahtarı."""
    return tr_lower(s).translate(_TR_FOLD)


_FIRST_NAMES_RAW = """
Ahmet Mehmet Mustafa Ali Hasan Hüseyin İbrahim İsmail Yusuf Murat Ömer Emre Burak Can Cem Efe Eren
Kerem Kaan Onur Serkan Volkan Barış Tolga Uğur Oğuz Berk Arda Deniz Furkan Ferhat Gökhan Hakan Halil
Kemal Levent Mert Metin Okan Orhan Ramazan Recep Selim Sinan Soner Süleyman Taner Tuncay Umut Utku
Yasin Yiğit Zafer Abdullah Adem Alperen Alper Anıl Aykut Bilal Bora Bülent Caner Cihan Doğan Erdem
Erkan Ersin Fatih Gürkan Harun Kadir Koray Mahir Necati Oktay Özgür Polat Rıza Sedat Selçuk Tayfun
Tarık Veli Yavuz Yunus Çağrı Çağlar Şükrü Ümit
Ayşe Fatma Emine Hatice Zeynep Elif Merve Büşra Esra Özlem Sibel Seda Derya Gamze Gizem Gül Gülşen
Hülya Işıl Kübra Melike Meryem Nur Nurcan Pınar Rabia Selin Sevgi Songül Sultan Şeyma Tuğba Yasemin
Yağmur Zehra Aslı Ayten Aylin Aysel Beyza Burcu Buse Ceren Cansu Damla Defne Dilara Ebru Ece Eda
Elçin Fadime Feyza Filiz Gökçe Hande İrem İpek Lale Leyla Melek Melis Nazlı Neslihan Nihal Nilay
Nisa Özge Sena Sevda Sevim Simge Tülay Yeliz Zübeyde Ümran Şule Şeyda
"""

FIRST_NAMES_FOLDED = frozenset(fold(n) for n in _FIRST_NAMES_RAW.split())

# Kişi adı gibi görünen ama kurum/üniversite/marka adının parçası olabilen belirteçler.
# Bunlardan biri ad adayının hemen yanındaysa ad olarak işaretlenmez.
ORG_WORDS_FOLDED = frozenset(fold(w) for w in """
Üniversitesi Universitesi University Teknik Bank Banka Bankası Holding A.Ş. AŞ Ltd Şti Hastanesi
Lisesi Okulu Koleji Kolej Enstitüsü Akademi Akademisi Vakfı Derneği Odası Grup Group Yazılım
Teknoloji Sigorta Market Gıda Otomotiv Enerji İnşaat Ticaret Sanayi Danışmanlık Hizmetleri
Laboratuvarı Merkezi Fakültesi Bölümü Müdürlüğü Başkanlığı Belediyesi Üniv. Inc Corp GmbH
""".split())

# Özgeçmiş bölüm başlıkları / genel sözcükler: başlık satırında ad sanılmasın.
SECTION_WORDS_FOLDED = frozenset(fold(w) for w in """
Özgeçmiş CV Curriculum Vitae Resume Profil Kişisel Bilgiler Bilgileri İletişim Eğitim Deneyim
İş Tecrübesi Yetenekler Beceriler Diller Sertifikalar Projeler Referanslar Hakkımda Özet Profesyonel
Professional Summary Education Experience Skills Languages Contact Personal Details
Mühendisi Mühendis Analisti Analist Uzmanı Uzman Yöneticisi Müdürü Geliştirici Developer Engineer
Analyst Manager Specialist Designer Tasarımcı Öğretmen Hemşire Doktor
""".split())

TITLE_TOKENS = ("Prof.", "Prof", "Doç.", "Doç", "Dr.", "Dr", "Öğr. Gör.", "Öğr.Gör.", "Sayın", "Bay",
                "Bayan", "Mr.", "Mr", "Ms.", "Ms", "Mrs.", "Mrs")

# Hassas/dolaylı alan etiketleri (satır başı "Etiket: değer" biçimi)
FIELD_LABELS = {
    "DOGUM_TARIHI": [r"Doğum\s*Tarihi", r"Doğum\s*Yeri\s*(?:ve|/|-)\s*Tarihi", r"Doğum\s*Yılı", r"D\.\s*Tarihi",
                     r"Date\s*of\s*Birth", r"Birth\s*Date", r"DOB", r"Born"],
    "MEDENI_DURUM": [r"Medeni\s*(?:Hali|Durumu?)", r"Marital\s*Status", r"Eş\s*(?:Adı|Mesleği)", r"Çocuk\s*Sayısı"],
    "ASKERLIK": [r"Askerlik(?:\s*Durumu)?", r"Military\s*(?:Service|Status)"],
    "CINSIYET": [r"Cinsiyet", r"Gender", r"Sex"],
    "UYRUK": [r"Uyruk", r"Uyruğu", r"Nationality", r"Vatandaşlık"],
    "DIN": [r"Din", r"Mezhep", r"Religion"],
    "KAN_GRUBU": [r"Kan\s*Grubu", r"Blood\s*(?:Type|Group)"],
    "SAGLIK_ENGEL": [r"Sağlık\s*Durumu", r"Engel(?:lilik)?(?:\s*Durumu)?", r"Kronik\s*Rahatsızlık", r"Disability"],
    "DERNEK_SENDIKA": [r"Sendika(?:\s*Üyeliği)?", r"Dernek\s*Üyelikleri?", r"Parti\s*Üyeliği", r"Vakıf\s*Üyelikleri?"],
    "FOTOGRAF": [r"Foto(?:ğ|g)raf", r"Photo"],
}

# Etiketi olmayan serbest metindeki dolaylı/hassas ifadeler
FREE_TEXT_PROXY = {
    "YAS": [r"\b\d{2}\s*yaşında\b", r"\b\d{2}\s*years\s*old\b", r"\b\d{2}\s*yaşındayım\b"],
    # Yalnızca KİŞİNİN KENDİSİNİ anlatan kalıplar: "evli çiftlere yönelik" gibi ürün/hizmet tanımları eşleşmez
    "MEDENI_DURUM": [
        r"\b(?:evliyim|bekarım|bekârım|boşanmışım|dulum)\b",
        r"\b(?:evli|bekâr|bekar|boşanmış|dul)\b(?=\s*(?:ve\s+\w+\s+çocuk|,|\.|$))(?:\s*ve\s*\w+\s*çocuk(?:lu|\s*sahibi|\s*annesi|\s*babası))?",
        r"\b\w+\s*çocuk(?:lu|\s*annesi|\s*babası)\b",
    ],
    # "askerliğimi tamamladım", "askerlik hizmetini yaptım" gibi kişisel beyan; "askerlik danışmanlığı" eşleşmez
    "ASKERLIK": [r"\baskerli(?:ğ|g)(?:imi|ini)\s*(?:\w+\s*){0,2}?(?:tamamla\w*|yap\w*|tecil\w*)\b",
                 r"\baskerlik\s+(?:hizmeti(?:ni)?\s+)?(?:tamamlandı|yapıldı|tecilli|muaf)\b",
                 r"\b(?:tecilli|muaftır)\b"],
    "SAGLIK_ENGEL": [r"\b%?\d{2}\s*(?:oranında\s*)?engelli(?:lik)?\b", r"\bengelli\s*(?:raporu|kartı|bireyim)\b",
                     r"\bkronik\s+\w+\s*(?:rahatsızlığım|hastalığım)\b"],
    "DERNEK_SENDIKA": [r"\b[\wçğıöşüÇĞİÖŞÜ]+(?:\s+[\wçğıöşüÇĞİÖŞÜ]+){0,3}\s+(?:Derneği|Vakfı|Sendikası)\s*(?:üyesi|üyeliği|üyeyim)\b"],
}
