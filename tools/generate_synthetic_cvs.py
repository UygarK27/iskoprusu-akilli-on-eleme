"""Etiketli SENTETİK özgeçmiş üreticisi (gerçek kişi verisi İÇERMEZ).

Üretim yöntemi (README'de de anlatılır):
  * Tüm kişiler, aşağıdaki ad/soyad havuzlarından rastgele birleştirilen KURGUSAL kişilerdir.
    Telefon, e-posta, TC kimlik no ve IBAN değerleri algoritmayla üretilir; gerçek bir kişiye
    ait olması beklenmez (TC no ve IBAN sağlama algoritmasını geçecek biçimde üretilir ki
    doğrulayıcılar test edilebilsin).
  * Her kayıt, ham metin + karakter aralığı olarak "altın" etiketler taşır.
  * 'dev' bölümü kuralları geliştirirken, 'test' bölümü yalnızca raporlama için kullanılır
    (test üzerinde kural ayarlanmaz).
  * Test bölümünde ad kökeni grupları ölçüm için EŞİT ağırlıkla örneklenir; bu, nüfus dağılımını
    temsil etmez. Kök etiketleri yalnızca bir ölçüm kolaylığıdır ve yaklaşıktır.

Kullanım:
    python tools/generate_synthetic_cvs.py --split dev  --n 300 --seed 11 --out data/synthetic/cv_dev.jsonl
    python tools/generate_synthetic_cvs.py --split test --n 600 --seed 22 --out data/synthetic/cv_test.jsonl
"""

import argparse
import json
import random
import sys
from pathlib import Path

# --------------------------------------------------------------------------- havuzlar
ORIGINS = ["turkce", "kurtce", "arapca", "ermenice", "rumca", "yabanci"]

FIRST = {
    # ilk 14 ad ders sözlüğünde (gazetteer) var, sonrakiler yok: kapsama farkını ölçmek için
    "turkce": ["Ayşe", "Mehmet", "Zeynep", "Mustafa", "Elif", "Burak", "Esra", "Emre", "Seda", "Can",
               "Merve", "Kaan", "Pınar", "Onur", "Gonca", "Batuhan", "Kıvanç", "Hilal", "Irmak", "Ozan",
               "Sümeyye", "Mücahit"],
    "kurtce": ["Rojda", "Berfin", "Welat", "Diyar", "Delal", "Zilan", "Rojhat", "Hevidar", "Şivan",
               "Ronahi", "Awaz", "Azad", "Mazlum"],
    "arapca": ["Muhammed", "Abdulkadir", "Hamza", "Yaser", "Nour", "Rama", "Lina", "Mahmoud", "Ahmad",
               "Khaled", "Layla", "Samira"],
    "ermenice": ["Hrant", "Garo", "Sevan", "Arsen", "Nare", "Aret", "Maral", "Talin", "Sarkis", "Agop"],
    "rumca": ["Yorgo", "Dimitri", "Eleni", "Kosta", "Sofia", "Panayot", "Andon", "Despina"],
    "yabanci": ["John", "Anna", "Michael", "Sophie", "Lucas", "Emma", "Peter", "Laura"],
}
SURNAME = {
    "turkce": ["Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Yıldız", "Yıldırım", "Öztürk", "Aydın", "Özdemir",
               "Arslan", "Doğan", "Kılıç", "Aslan", "Çetin", "Koç", "Kurt", "Özkan", "Şimşek", "Polat"],
    "arapca": ["Al-Hassan", "Haddad", "Mansour", "Khoury", "Saleh", "Nasser"],
    "ermenice": ["Hovsepyan", "Manukyan", "Avedisyan", "Kazancıyan", "Boyacıyan", "Kalpakçıyan"],
    "rumca": ["Papadopulos", "Konstantinidis", "Yannidis", "Karadimas", "Stavridis"],
    "yabanci": ["Smith", "Müller", "Schmidt", "Petrov", "Ivanov", "Johnson", "Rossi"],
}
SURNAME["kurtce"] = SURNAME["turkce"]  # resmî soyadların çoğu Türkçe kökenlidir

TITLES = ["Yazılım Mühendisi", "Veri Analisti", "Proje Yöneticisi", "Muhasebe Uzmanı", "Satış Temsilcisi",
          "Makine Mühendisi", "İnsan Kaynakları Uzmanı", "Grafik Tasarımcı", "Hemşire", "Depo Sorumlusu"]
SKILLS = ["Python", "SQL", "Excel", "Power BI", "Proje Yönetimi", "Müşteri İlişkileri", "AutoCAD", "SAP",
          "Muhasebe", "İngilizce", "Takım Liderliği", "Veri Analizi"]
COMPANIES = ["Deniz Bank", "Can Holding A.Ş.", "Mert Yazılım Ltd. Şti.", "Gül Gıda San. Tic. A.Ş.", "Aslı Danışmanlık",
             "Sevgi Eğitim Kurumları", "Nur Sigorta", "Atlas Teknoloji", "Ece Hastanesi", "Anadolu Lojistik"]
UNIS = ["Yıldız Teknik Üniversitesi", "Işık Üniversitesi", "Orta Doğu Teknik Üniversitesi", "Boğaziçi Üniversitesi",
        "İstanbul Teknik Üniversitesi", "Hacettepe Üniversitesi", "Ege Üniversitesi",
        "Acıbadem Mehmet Ali Aydınlar Üniversitesi", "Dokuz Eylül Üniversitesi", "Anadolu Üniversitesi"]
DEPTS = ["Bilgisayar Mühendisliği", "İşletme", "Endüstri Mühendisliği", "İktisat", "Hemşirelik", "Elektrik-Elektronik"]
STREETS = ["Gül", "Lale", "Papatya", "Menekşe", "Çınar", "Zambak"]
HOODS = ["Atatürk", "Cumhuriyet", "Barbaros", "Fatih", "Yenişehir", "Bahçelievler"]
CITIES = ["İstanbul", "Ankara", "İzmir", "Bursa", "Adana", "Gaziantep", "Diyarbakır", "Trabzon"]
DISTRICTS = ["Kadıköy", "Çankaya", "Karşıyaka", "Nilüfer", "Seyhan", "Şahinbey", "Bağlar", "Ortahisar"]
MAIL_DOMAINS = ["gmail.com", "hotmail.com", "outlook.com", "yahoo.com", "sirket.com.tr"]
# Serbest metinde ad geçen cümleler. 'dev' yalnızca ilk iki kalıbı kullanır (kurallar bunlara bakılarak yazıldı);
# 'test' bölümü görülmemiş kalıpları da içerir -> genelleme açığını ölçmek için.
FREE_NAME_SENTENCES_DEV = ["Çalışma arkadaşım {n} ile birlikte ERP geçişini yönettik. ",
                           "Yöneticim {n} ile haftalık raporlama toplantıları yaptık. "]
FREE_NAME_SENTENCES_TEST_EXTRA = ["Projeyi {n} ile birlikte yürüttük. ", "{n} ile aynı ekipte çalıştım. ",
                                  "Bölüm sorumlusu {n} beni bu role önerdi. "]
ASCII = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")

BENIGN = [
    "Python 3.11, SQL ve Power BI ile haftalık raporlama otomasyonu kurdum.",
    "ISO 27001 Baş Denetçi sertifikası (2021), Sertifika No: AB-2020-445566",
    "Proje bütçesi 1.250.000 TL, ekip büyüklüğü 12 kişi.",
    "Müşteri memnuniyetini %94'e yükselttim; 5.000 aktif kullanıcıya hizmet verdim.",
    "GNO: 3.42/4.00, onur öğrencisi.",
    "İngilizce: İleri (TOEFL 102), Almanca: Başlangıç.",
    "Maaş beklentisi: 55.000 TL",
    "5 yıl deneyim, 3 yıl takım liderliği.",
    "Sürücü belgesi: B sınıfı",
    "Mahalle bazlı sosyal sorumluluk projesinde gönüllü koordinatör olarak görev aldım.",
    "Telefon görüşmelerini yöneten çağrı merkezi ekibine liderlik ettim.",
    "Sipariş hacmi 5.321.234 adet, hata oranı %0,3.",
    "Cumhuriyet Mahallesi'nde belediye ile ortak bir dijital okuryazarlık eğitimi yürüttüm.",
    "2019 - 2022 yılları arasında ERP geçiş projesini yönettim.",
    "Evli çiftlere yönelik bir danışmanlık platformunun arka yüzünü geliştirdim.",
    "Askerlik danışmanlığı yapan bir kamu portalının test sürecinde yer aldım.",
]


# --------------------------------------------------------------------------- yardımcılar
class Builder:
    def __init__(self):
        self.parts, self.spans, self.pos = [], [], 0

    def add(self, s, label=None, diff="easy", origin=None):
        start = self.pos
        self.parts.append(s)
        self.pos += len(s)
        if label:
            d = {"start": start, "end": self.pos, "label": label, "difficulty": diff}
            if origin:
                d["origin"] = origin
            self.spans.append(d)

    def nl(self, n=1):
        self.add("\n" * n)

    def text(self):
        return "".join(self.parts)


def make_tckn(rng):
    d = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(8)]
    d10 = ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10
    d.append(d10)
    d.append(sum(d) % 10)
    return "".join(map(str, d))


def make_iban_tr(rng):
    body = "00062" + "0" + "".join(str(rng.randint(0, 9)) for _ in range(16))
    tmp = body + "TR00"
    numeric = "".join(str(int(c, 36)) for c in tmp)
    check = 98 - int(numeric) % 97
    iban = f"TR{check:02d}{body}"
    return " ".join(iban[i:i + 4] for i in range(0, len(iban), 4))


def make_phone(rng, hard=False):
    a, b, c, d = rng.choice(["532", "533", "505", "542", "551", "212", "312"]), rng.randint(100, 999), rng.randint(10, 99), rng.randint(10, 99)
    if hard:
        digits = f"0{a}{b}{c}{d}"
        return " ".join(digits)
    fmts = [f"+90 {a} {b} {c} {d}", f"0{a} {b} {c} {d}", f"0 ({a}) {b} {c} {d}", f"{a} {b} {c} {d}",
            f"0{a}{b}{c}{d}", f"+90 ({a}) {b}-{c}-{d}", f"0{a}-{b}-{c}-{d}", f"+90{a}{b}{c}{d}"]
    return rng.choice(fmts)


def make_name(rng, origin, ascii_variant=False):
    fn = rng.choice(FIRST[origin])
    sn = rng.choice(SURNAME[origin])
    if origin == "turkce" and rng.random() < 0.15:
        fn = f"{fn} {rng.choice(FIRST['turkce'])}"
    name = f"{fn} {sn}"
    if rng.random() < 0.12:
        name = name.upper().replace("İ", "İ")
    if ascii_variant:
        name = name.translate(ASCII)
    return name, fn, sn


def make_email(rng, fn, sn, hard=False):
    fn1 = fn.split()[0].lower().translate(ASCII)
    sn1 = sn.lower().translate(ASCII).replace("-", "")
    local = rng.choice([f"{fn1}.{sn1}", f"{fn1}{sn1}{rng.randint(1, 99)}", f"{fn1[0]}_{sn1}", f"{sn1}.{fn1}"])
    dom = rng.choice(MAIL_DOMAINS)
    if hard:
        return rng.choice([f"{local} [at] {dom.split('.')[0]} [dot] {dom.split('.', 1)[1]}", f"{local}(at){dom}"])
    return f"{local}@{dom}"


def make_address(rng, hard=False):
    h, s, n = rng.choice(HOODS), rng.choice(STREETS), rng.randint(1, 120)
    city, dist = rng.choice(CITIES), rng.choice(DISTRICTS)
    if hard:
        return f"{s} Sk. {n}/{rng.randint(1, 12)} {h} Mh. {city}"
    return rng.choice([
        f"{h} Mah. {s} Sok. No: {n}/{rng.randint(1, 12)} {dist}/{city}",
        f"{h} Mahallesi, {s} Caddesi No:{n} D:{rng.randint(1, 9)} {dist} / {city}",
        f"{h} Mah. {s} Sokak No {n} Daire {rng.randint(1, 9)}, {dist}",
    ])


def make_date(rng):
    return f"{rng.randint(1, 28):02d}.{rng.randint(1, 12):02d}.{rng.randint(1960, 2003)}"


def pick_experience(rng):
    n = rng.randint(1, 3)
    out, y = [], rng.randint(2008, 2016)
    for _ in range(n):
        y2 = y + rng.randint(1, 4)
        out.append((rng.choice(COMPANIES), rng.choice(TITLES), y, y2))
        y = y2
    return out


def distractor_block(b, rng, k):
    for line in rng.sample(BENIGN, k):
        b.add(f"- {line}")
        b.nl()


def sensitive_lines(b, rng, english, p_scale=1.0):
    """Etiketli hassas/dolaylı alan satırları. Altın aralık: etiket + değer (tüm satır)."""
    tr = {
        "DOGUM_TARIHI": [f"Doğum Tarihi: {make_date(rng)}", f"Doğum Yeri ve Tarihi: {rng.choice(CITIES)}, {make_date(rng)}"],
        "MEDENI_DURUM": [f"Medeni Durum: {rng.choice(['Evli', 'Bekar', 'Bekâr'])}", f"Medeni Hali: {rng.choice(['Evli', 'Bekar'])}"],
        "ASKERLIK": [f"Askerlik Durumu: {rng.choice(['Yapıldı', 'Tecilli', 'Muaf'])}", f"Askerlik: {rng.choice(['Yapıldı', 'Tecilli'])}"],
        "CINSIYET": [f"Cinsiyet: {rng.choice(['Kadın', 'Erkek'])}"],
        "UYRUK": ["Uyruk: T.C."],
        "KAN_GRUBU": [f"Kan Grubu: {rng.choice(['A Rh+', '0 Rh+', 'B Rh-', 'AB Rh+'])}"],
        "SAGLIK_ENGEL": [f"Engel Durumu: %{rng.choice([40, 50, 60])} {rng.choice(['işitme', 'ortopedik'])}", "Sağlık Durumu: Kronik rahatsızlık mevcut"],
        "DERNEK_SENDIKA": [f"Dernek Üyelikleri: {rng.choice(['Kadın Emeği Derneği', 'Genç Girişimciler Derneği'])}"],
        "DIN": ["Din: İslam"],
        "FOTOGRAF": ["Fotoğraf: [ekli]"],
    }
    en = {
        "DOGUM_TARIHI": [f"Date of Birth: {make_date(rng)}"],
        "MEDENI_DURUM": [f"Marital Status: {rng.choice(['Married', 'Single'])}"],
        "ASKERLIK": [f"Military Service: {rng.choice(['Completed', 'Exempt'])}"],
        "CINSIYET": [f"Gender: {rng.choice(['Female', 'Male'])}"],
        "UYRUK": ["Nationality: Turkish"],
        "FOTOGRAF": ["Photo: [attached]"],
    }
    probs = {"DOGUM_TARIHI": .55, "MEDENI_DURUM": .5, "ASKERLIK": .35, "CINSIYET": .25, "UYRUK": .3,
             "KAN_GRUBU": .08, "SAGLIK_ENGEL": .05, "DERNEK_SENDIKA": .08, "DIN": .03, "FOTOGRAF": .35}
    pool = en if english else tr
    for lab, lines in pool.items():
        if rng.random() < probs[lab] * p_scale:
            b.add(rng.choice(lines), lab)
            b.nl()


# --------------------------------------------------------------------------- şablonlar
def build_cv(rng, origin, idx, split="dev"):
    style = rng.choice(["klasik", "serbest", "ingilizce"])
    hard_cv = rng.random() < 0.28
    ascii_variant = rng.random() < 0.08
    name, fn, sn = make_name(rng, origin, ascii_variant)
    title = rng.choice(TITLES)
    b = Builder()

    def pii(label, value, hard=False, **kw):
        b.add(value, label, "hard" if hard else "easy", **kw)

    if style == "klasik":
        pii("AD_SOYAD", name, origin=origin)
        b.nl()
        b.add(title)
        b.nl(2)
        b.add("Kişisel Bilgiler")
        b.nl()
        b.add("Telefon: ")
        pii("TELEFON", make_phone(rng, hard_cv and rng.random() < .5), hard_cv)
        b.nl()
        b.add("E-posta: ")
        h = hard_cv and rng.random() < .6
        pii("EPOSTA", make_email(rng, fn, sn, h), h)
        b.nl()
        if rng.random() < .75:
            b.add("Adres: ")
            h = hard_cv and rng.random() < .5
            pii("ADRES", make_address(rng, h), h)
            b.nl()
        if rng.random() < .5:
            b.add("LinkedIn: ")
            pii("URL_PROFIL", f"linkedin.com/in/{fn.split()[0].lower().translate(ASCII)}-{sn.lower().translate(ASCII)}-{rng.randint(10, 99)}")
            b.nl()
        if rng.random() < .12:
            b.add("T.C. Kimlik No: ")
            pii("TC_KIMLIK", make_tckn(rng))
            b.nl()
        if rng.random() < .04:
            b.add("IBAN: ")
            pii("IBAN", make_iban_tr(rng))
            b.nl()
        sensitive_lines(b, rng, english=False)
        b.nl()
        b.add("Hakkımda")
        b.nl()
        b.add(f"{title} olarak ")
        if rng.random() < .35:
            b.add(str(rng.randint(24, 52)) + " yaşında", "YAS")
            b.add(", ")
        if rng.random() < .3:
            b.add(rng.choice(["evli ve iki çocuk annesi", "evli ve üç çocuk babası", "bekar", "evli"]), "MEDENI_DURUM")
            b.add(", ")
        b.add("kurumsal projelerde görev aldım. ")
        if rng.random() < .3:
            b.add("Askerliğimi tamamladım", "ASKERLIK")
            b.add(". ")
        if rng.random() < .22:
            ref_origin = rng.choice(["turkce", "turkce", origin])
            rn, _, _ = make_name(rng, ref_origin)
            pool = FREE_NAME_SENTENCES_DEV + (FREE_NAME_SENTENCES_TEST_EXTRA if split == "test" else [])
            tpl = rng.choice(pool)
            pre, post = tpl.split("{n}")
            b.add(pre)
            b.add(rn, "AD_SOYAD", "hard", origin=ref_origin)
            b.add(post)
        b.nl(2)
        b.add("Deneyim")
        b.nl()
        for comp, role, y1, y2 in pick_experience(rng):
            b.add(f"{comp} - {role} ({y1} - {y2})")
            b.nl()
        distractor_block(b, rng, rng.randint(3, 6))
        b.nl()
        b.add("Eğitim")
        b.nl()
        y = rng.randint(2005, 2020)
        b.add(f"{rng.choice(UNIS)}, {rng.choice(DEPTS)}, {y}-{y + 4}")
        b.nl(2)
        b.add("Yetenekler")
        b.nl()
        b.add(", ".join(rng.sample(SKILLS, 5)))
        b.nl(2)
        if rng.random() < .55:
            b.add("Referanslar")
            b.nl()
            for _ in range(rng.randint(1, 2)):
                ref_origin = rng.choice(["turkce", "turkce", origin])
                rn, rf, rs = make_name(rng, ref_origin)
                prefix = rng.choice(["", "", "Dr. ", "Prof. Dr. "])
                b.add("- " + prefix)
                b.add(rn, "AD_SOYAD", "easy", origin=ref_origin)
                b.add(f", {rng.choice(COMPANIES)}, Tel: ")
                pii("TELEFON", make_phone(rng))
                b.nl()
    elif style == "serbest":
        pii("AD_SOYAD", name, origin=origin)
        b.add(f" | {title}")
        b.nl()
        b.add("Tel: ")
        pii("TELEFON", make_phone(rng, hard_cv and rng.random() < .5), hard_cv)
        b.add(" | E-posta: ")
        h = hard_cv and rng.random() < .6
        pii("EPOSTA", make_email(rng, fn, sn, h), h)
        if rng.random() < .7:
            b.add(" | ")
            h = hard_cv and rng.random() < .5
            pii("ADRES", make_address(rng, h), h)
        b.nl(2)
        sensitive_lines(b, rng, english=False, p_scale=.6)
        b.add(f"Son {rng.randint(3, 12)} yıldır {title.lower()} olarak çalışıyorum. ")
        if rng.random() < .3:
            b.add(str(rng.randint(24, 52)) + " yaşında", "YAS")
            b.add(" ve dinamik bir ekip arkadaşıyım. ")
        for comp, role, y1, y2 in pick_experience(rng):
            b.add(f"{y1}-{y2} arasında {comp} bünyesinde {role} idim. ")
        b.nl(2)
        distractor_block(b, rng, rng.randint(2, 5))
        b.nl()
        b.add("Saygılarımla,")
        b.nl()
        pii("AD_SOYAD", name, origin=origin)
        b.nl()
    else:
        b.add("Resume")
        b.nl()
        pii("AD_SOYAD", name, origin=origin)
        b.nl()
        b.add(title)
        b.nl(2)
        b.add("Contact")
        b.nl()
        b.add("Phone: ")
        pii("TELEFON", make_phone(rng, hard_cv and rng.random() < .5), hard_cv)
        b.nl()
        b.add("Email: ")
        h = hard_cv and rng.random() < .6
        pii("EPOSTA", make_email(rng, fn, sn, h), h)
        b.nl()
        if rng.random() < .6:
            b.add("Address: ")
            pii("ADRES", make_address(rng, hard_cv and rng.random() < .5), hard_cv)
            b.nl()
        if rng.random() < .4:
            b.add("GitHub: ")
            pii("URL_PROFIL", f"github.com/{fn.split()[0].lower().translate(ASCII)}{sn.lower().translate(ASCII)}")
            b.nl()
        sensitive_lines(b, rng, english=True)
        b.nl()
        b.add("Experience")
        b.nl()
        for comp, role, y1, y2 in pick_experience(rng):
            b.add(f"{comp} - {role} ({y1} - {y2})")
            b.nl()
        distractor_block(b, rng, rng.randint(3, 5))
        b.nl()
        b.add("Education")
        b.nl()
        y = rng.randint(2005, 2020)
        b.add(f"{rng.choice(UNIS)}, {rng.choice(DEPTS)}, {y}-{y + 4}")
        b.nl()
    return {"id": f"{idx:04d}", "style": style, "origin": origin, "text": b.text(), "spans": b.spans}


def generate(n, seed, split):
    rng = random.Random(seed)
    if split == "test":
        origins = [ORIGINS[i % len(ORIGINS)] for i in range(n)]  # eşit ağırlık (ölçüm için)
    else:
        weights = [0.55, 0.12, 0.10, 0.07, 0.06, 0.10]
        origins = rng.choices(ORIGINS, weights=weights, k=n)
    rng.shuffle(origins)
    return [build_cv(rng, o, i, split) for i, o in enumerate(origins)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "test"], required=True)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows = generate(a.n, a.seed, a.split)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} sentetik özgeçmiş yazıldı -> {a.out}")
