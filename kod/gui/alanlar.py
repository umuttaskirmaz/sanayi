"""Formlarda kullanılan alan tanımları ve seçenek listeleri."""

UZMANLIKLAR = ["Motor", "Oto Elektrik", "Kaporta-Boya", "Fren-Balata", "Lastik-Jant",
               "Şanzıman", "Klima", "Egzoz", "Genel Mekanik"]
KATEGORILER = ["Motor", "Elektrik", "Fren", "Süspansiyon", "Kaporta", "Şanzıman",
               "Soğutma", "Egzoz", "Filtre-Yağ", "Lastik-Jant", "Diğer"]

USTA_ALANLARI = [
    {"anahtar": "dukkan_adi", "etiket": "Dükkân adı"},
    {"anahtar": "ad_soyad", "etiket": "Usta adı soyadı"},
    {"anahtar": "uzmanlik", "etiket": "Uzmanlık", "tur": "secim", "secenekler": UZMANLIKLAR},
    {"anahtar": "telefon", "etiket": "Telefon", "ipucu": "örn. 0532 111 22 33"},
    {"anahtar": "adres", "etiket": "Blok / dükkân no", "zorunlu": False, "ipucu": "örn. C Blok No:14"},
]

PARCA_ALANLARI = [
    {"anahtar": "kod", "etiket": "Parça kodu", "ipucu": "örn. BSH-0986"},
    {"anahtar": "ad", "etiket": "Parça adı"},
    {"anahtar": "kategori", "etiket": "Kategori", "tur": "secim", "secenekler": KATEGORILER},
    {"anahtar": "uyumlu_arac", "etiket": "Uyumlu araç", "zorunlu": False,
     "ipucu": "örn. Fiat Doblo 1.3 Mjet"},
    {"anahtar": "adet", "etiket": "Adet", "tur": "tamsayi"},
    {"anahtar": "min_stok", "etiket": "Kritik stok seviyesi", "tur": "tamsayi",
     "ipucu": "Adet bu sayıya düşünce parça kırmızı görünür"},
    {"anahtar": "fiyat", "etiket": "Birim fiyat", "tur": "ondalik"},
]

AYIRTMA_ALANLARI = [
    {"anahtar": "adet", "etiket": "Ayırtılacak adet", "tur": "tamsayi", "en_az": 1},
    {"anahtar": "tur", "etiket": "Ayırtma türü", "tur": "secim",
     "secenekler": [("ODUNC", "Ödünç (iş bitince iade edilecek)"),
                    ("SATIS", "Satın alma (tutar hesabıma borç yazılır)")]},
    {"anahtar": "aciklama", "etiket": "Not", "tur": "uzun", "zorunlu": False,
     "ipucu": "örn. Akşama kadar lazım, müşteri bekliyor"},
]

ILAN_ALANLARI = [
    {"anahtar": "aranan", "etiket": "Aranan parça"},
    {"anahtar": "aciklama", "etiket": "Açıklama", "tur": "uzun", "zorunlu": False,
     "ipucu": "Araç, model yılı, aciliyet..."},
]

HESAP_ISLEM_SECENEKLERI = [
    ("BORC_YAZ", "Borç yaz — karşı taraf bana borçlandı"),
    ("ODEME_ALDIM", "Ödeme aldım — karşı taraf bana ödedi"),
    ("BORCLANDIM", "Borçlandım — ben karşı tarafa borçlandım"),
    ("ODEME_YAPTIM", "Ödeme yaptım — ben karşı tarafa ödedim"),
]

HAREKET_DUZENLE_ALANLARI = [
    {"anahtar": "tutar", "etiket": "Tutar", "tur": "ondalik", "en_az": 0},
    {"anahtar": "aciklama", "etiket": "Açıklama", "zorunlu": False},
]
