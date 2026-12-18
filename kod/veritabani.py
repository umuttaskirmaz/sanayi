"""VeriTabani sınıfı: uygulamadaki bütün SQL işlemleri bu dosyadadır.
Tüm sorgular parametreli yazılmıştır (? işaretleri), string birleştirme yoktur."""
import sqlite3

TABLOLAR = """
CREATE TABLE IF NOT EXISTS ustalar (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad    TEXT    NOT NULL,
    dukkan_adi  TEXT    NOT NULL UNIQUE,
    uzmanlik    TEXT    NOT NULL,
    telefon     TEXT    NOT NULL,
    adres       TEXT
);

CREATE TABLE IF NOT EXISTS parcalar (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    usta_id      INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    kod          TEXT    NOT NULL,
    ad           TEXT    NOT NULL,
    kategori     TEXT    NOT NULL,
    uyumlu_arac  TEXT,
    adet         INTEGER NOT NULL DEFAULT 0 CHECK (adet >= 0),
    min_stok     INTEGER NOT NULL DEFAULT 1 CHECK (min_stok >= 0),
    fiyat        REAL    NOT NULL DEFAULT 0 CHECK (fiyat >= 0),
    UNIQUE (usta_id, kod)
);

CREATE TABLE IF NOT EXISTS talepler (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    parca_id         INTEGER NOT NULL REFERENCES parcalar(id) ON DELETE CASCADE,
    isteyen_usta_id  INTEGER NOT NULL REFERENCES ustalar(id)  ON DELETE CASCADE,
    adet             INTEGER NOT NULL CHECK (adet > 0),
    tur              TEXT    NOT NULL CHECK (tur IN ('ODUNC', 'SATIS')),
    durum            TEXT    NOT NULL DEFAULT 'BEKLIYOR'
                             CHECK (durum IN ('BEKLIYOR', 'ONAYLANDI', 'REDDEDILDI', 'IADE_EDILDI')),
    aciklama         TEXT,
    tarih            TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS ilanlar (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    usta_id   INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    aranan    TEXT    NOT NULL,
    aciklama  TEXT,
    tarih     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS mesajlar (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    gonderen_usta_id  INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    alici_usta_id     INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    metin             TEXT    NOT NULL,
    okundu            INTEGER NOT NULL DEFAULT 0 CHECK (okundu IN (0, 1)),
    tarih             TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    CHECK (gonderen_usta_id <> alici_usta_id)
);

-- Esnaf arası cari hesap: BORC = borçlu, alacaklıya borçlandı; ODEME = borçlu, alacaklıya ödedi
CREATE TABLE IF NOT EXISTS hesap_hareketleri (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    alacakli_usta_id  INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    borclu_usta_id    INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    tur               TEXT    NOT NULL CHECK (tur IN ('BORC', 'ODEME')),
    tutar             REAL    NOT NULL CHECK (tutar > 0),
    aciklama          TEXT,
    talep_id          INTEGER REFERENCES talepler(id) ON DELETE SET NULL,
    tarih             TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    CHECK (alacakli_usta_id <> borclu_usta_id)
);
"""

HAREKET_SORGUSU = """
    SELECT h.*, a.dukkan_adi AS alacakli_dukkan, b.dukkan_adi AS borclu_dukkan
    FROM hesap_hareketleri h
    JOIN ustalar a ON a.id = h.alacakli_usta_id
    JOIN ustalar b ON b.id = h.borclu_usta_id
"""

# Talep sorgularında ortak kısım: parça adı ve iki dükkânın adı birleştirilir
TALEP_SORGUSU = """
    SELECT t.*, p.ad AS parca_ad, p.kod AS parca_kod, p.usta_id AS veren_usta_id,
           i.dukkan_adi AS isteyen_dukkan, v.dukkan_adi AS veren_dukkan
    FROM talepler t
    JOIN parcalar p ON p.id = t.parca_id
    JOIN ustalar  i ON i.id = t.isteyen_usta_id
    JOIN ustalar  v ON v.id = p.usta_id
"""


class VeriTabani:
    def __init__(self, dosya_adi="sanayi.db"):
        self.dosya_adi = dosya_adi
        self.baglanti = sqlite3.connect(dosya_adi)
        self.baglanti.row_factory = sqlite3.Row
        self.baglanti.execute("PRAGMA foreign_keys = ON")
        self.tablolari_olustur()
        if self.usta_sayisi() == 0:
            self.ornek_veri_ekle()

    # ---------- genel ----------
    def tablolari_olustur(self):
        self.baglanti.executescript(TABLOLAR)

    def _getir(self, sql, parametreler=()):
        return self.baglanti.execute(sql, parametreler).fetchall()

    def _getir_bir(self, sql, parametreler=()):
        return self.baglanti.execute(sql, parametreler).fetchone()

    def _calistir(self, sql, parametreler=()):
        imlec = self.baglanti.execute(sql, parametreler)
        self.baglanti.commit()
        return imlec.lastrowid

    def kapat(self):
        self.baglanti.close()

    # ---------- ustalar ----------
    def usta_sayisi(self):
        return self._getir_bir("SELECT COUNT(*) FROM ustalar")[0]

    def usta_listele(self):
        return self._getir("SELECT * FROM ustalar ORDER BY dukkan_adi")

    def usta_getir(self, usta_id):
        return self._getir_bir("SELECT * FROM ustalar WHERE id = ?", (usta_id,))

    def usta_ekle(self, ad_soyad, dukkan_adi, uzmanlik, telefon, adres):
        return self._calistir(
            "INSERT INTO ustalar (ad_soyad, dukkan_adi, uzmanlik, telefon, adres) VALUES (?, ?, ?, ?, ?)",
            (ad_soyad, dukkan_adi, uzmanlik, telefon, adres))

    def usta_guncelle(self, usta_id, ad_soyad, dukkan_adi, uzmanlik, telefon, adres):
        self._calistir(
            "UPDATE ustalar SET ad_soyad = ?, dukkan_adi = ?, uzmanlik = ?, telefon = ?, adres = ? "
            "WHERE id = ?",
            (ad_soyad, dukkan_adi, uzmanlik, telefon, adres, usta_id))

    def usta_sil(self, usta_id):
        self._calistir("DELETE FROM ustalar WHERE id = ?", (usta_id,))

    # ---------- parçalar ----------
    def parca_listele(self, usta_id):
        return self._getir("SELECT * FROM parcalar WHERE usta_id = ? ORDER BY ad", (usta_id,))

    def parca_getir(self, parca_id):
        return self._getir_bir("SELECT * FROM parcalar WHERE id = ?", (parca_id,))

    def parca_ekle(self, usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat):
        return self._calistir(
            "INSERT INTO parcalar (usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat))

    def parca_guncelle(self, parca_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat):
        self._calistir(
            "UPDATE parcalar SET kod = ?, ad = ?, kategori = ?, uyumlu_arac = ?, adet = ?, "
            "min_stok = ?, fiyat = ? WHERE id = ?",
            (kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat, parca_id))

    def parca_sil(self, parca_id):
        self._calistir("DELETE FROM parcalar WHERE id = ?", (parca_id,))

    def parca_ara(self, metin, kategori, haric_usta_id):
        desen = "%" + metin + "%"
        return self._getir(
            "SELECT p.*, u.dukkan_adi, u.ad_soyad, u.telefon "
            "FROM parcalar p JOIN ustalar u ON u.id = p.usta_id "
            "WHERE p.usta_id <> ? AND p.adet > 0 "
            "AND (p.ad LIKE ? OR p.kod LIKE ? OR p.uyumlu_arac LIKE ?) "
            "AND (? IS NULL OR p.kategori = ?) "
            "ORDER BY p.ad",
            (haric_usta_id, desen, desen, desen, kategori, kategori))

    # ---------- talepler ----------
    def talep_getir(self, talep_id):
        return self._getir_bir(TALEP_SORGUSU + " WHERE t.id = ?", (talep_id,))

    def gelen_talepler(self, usta_id):
        return self._getir(TALEP_SORGUSU + " WHERE p.usta_id = ? ORDER BY t.tarih DESC", (usta_id,))

    def giden_talepler(self, usta_id):
        return self._getir(TALEP_SORGUSU + " WHERE t.isteyen_usta_id = ? ORDER BY t.tarih DESC",
                           (usta_id,))

    def talep_ekle(self, parca_id, isteyen_usta_id, adet, tur, aciklama):
        return self._calistir(
            "INSERT INTO talepler (parca_id, isteyen_usta_id, adet, tur, aciklama) VALUES (?, ?, ?, ?, ?)",
            (parca_id, isteyen_usta_id, adet, tur, aciklama))

    def talep_durumu_ve_stok_guncelle(self, talep_id, yeni_durum, parca_id, yeni_adet):
        """Talep durumu ile parça adedini aynı anda değiştirir; biri olmazsa ikisi de olmaz."""
        with self.baglanti:
            self.baglanti.execute("UPDATE talepler SET durum = ? WHERE id = ?", (yeni_durum, talep_id))
            self.baglanti.execute("UPDATE parcalar SET adet = ? WHERE id = ?", (yeni_adet, parca_id))

    def satis_onayini_kaydet(self, talep_id, parca_id, yeni_adet, alacakli_id, borclu_id, tutar,
                             aciklama):
        """Satış onayında üç işlem birlikte yapılır: durum, stok ve borç kaydı."""
        with self.baglanti:
            self.baglanti.execute("UPDATE talepler SET durum = 'ONAYLANDI' WHERE id = ?", (talep_id,))
            self.baglanti.execute("UPDATE parcalar SET adet = ? WHERE id = ?", (yeni_adet, parca_id))
            self.baglanti.execute(
                "INSERT INTO hesap_hareketleri (alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama, "
                "talep_id) VALUES (?, ?, 'BORC', ?, ?, ?)",
                (alacakli_id, borclu_id, tutar, aciklama, talep_id))

    def talep_durumu_guncelle(self, talep_id, yeni_durum):
        self._calistir("UPDATE talepler SET durum = ? WHERE id = ?", (yeni_durum, talep_id))

    def talep_sil(self, talep_id):
        self._calistir("DELETE FROM talepler WHERE id = ?", (talep_id,))

    # ---------- ilanlar ----------
    def ilan_listele(self):
        return self._getir(
            "SELECT il.*, u.dukkan_adi, u.telefon FROM ilanlar il "
            "JOIN ustalar u ON u.id = il.usta_id ORDER BY il.tarih DESC")

    def ilan_getir(self, ilan_id):
        return self._getir_bir("SELECT * FROM ilanlar WHERE id = ?", (ilan_id,))

    def ilan_ekle(self, usta_id, aranan, aciklama):
        return self._calistir("INSERT INTO ilanlar (usta_id, aranan, aciklama) VALUES (?, ?, ?)",
                              (usta_id, aranan, aciklama))

    def ilan_guncelle(self, ilan_id, aranan, aciklama):
        self._calistir("UPDATE ilanlar SET aranan = ?, aciklama = ? WHERE id = ?",
                       (aranan, aciklama, ilan_id))

    def ilan_sil(self, ilan_id):
        self._calistir("DELETE FROM ilanlar WHERE id = ?", (ilan_id,))

    # ---------- mesajlar ----------
    def mesaj_ekle(self, gonderen_usta_id, alici_usta_id, metin):
        return self._calistir(
            "INSERT INTO mesajlar (gonderen_usta_id, alici_usta_id, metin) VALUES (?, ?, ?)",
            (gonderen_usta_id, alici_usta_id, metin))

    def konusma_getir(self, usta_id, diger_usta_id):
        return self._getir(
            "SELECT * FROM mesajlar "
            "WHERE (gonderen_usta_id = ? AND alici_usta_id = ?) "
            "   OR (gonderen_usta_id = ? AND alici_usta_id = ?) "
            "ORDER BY tarih, id",
            (usta_id, diger_usta_id, diger_usta_id, usta_id))

    def kullanici_mesajlari(self, usta_id):
        """Ustanın gönderdiği ya da aldığı bütün mesajlar, en yeni önce."""
        return self._getir(
            "SELECT * FROM mesajlar WHERE gonderen_usta_id = ? OR alici_usta_id = ? "
            "ORDER BY tarih DESC, id DESC", (usta_id, usta_id))

    def mesajlari_okundu_yap(self, alici_usta_id, gonderen_usta_id):
        self._calistir("UPDATE mesajlar SET okundu = 1 WHERE alici_usta_id = ? AND gonderen_usta_id = ?",
                       (alici_usta_id, gonderen_usta_id))

    def mesaj_getir(self, mesaj_id):
        return self._getir_bir("SELECT * FROM mesajlar WHERE id = ?", (mesaj_id,))

    def mesaj_sil(self, mesaj_id):
        self._calistir("DELETE FROM mesajlar WHERE id = ?", (mesaj_id,))

    # ---------- hesap hareketleri ----------
    def hareket_ekle(self, alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama):
        return self._calistir(
            "INSERT INTO hesap_hareketleri (alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama) "
            "VALUES (?, ?, ?, ?, ?)", (alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama))

    def hareket_getir(self, hareket_id):
        return self._getir_bir(HAREKET_SORGUSU + " WHERE h.id = ?", (hareket_id,))

    def hareket_guncelle(self, hareket_id, tutar, aciklama):
        self._calistir("UPDATE hesap_hareketleri SET tutar = ?, aciklama = ? WHERE id = ?",
                       (tutar, aciklama, hareket_id))

    def hareket_sil(self, hareket_id):
        self._calistir("DELETE FROM hesap_hareketleri WHERE id = ?", (hareket_id,))

    def usta_hareketleri(self, usta_id):
        return self._getir(
            HAREKET_SORGUSU + " WHERE h.alacakli_usta_id = ? OR h.borclu_usta_id = ? "
            "ORDER BY h.tarih DESC, h.id DESC", (usta_id, usta_id))

    # ---------- örnek veri ----------
    def ornek_veri_ekle(self):
        """Veri tabanı ilk kez oluşturulunca birkaç hayali dükkân ve parça ekler."""
        ustalar = [
            ("Mehmet Kaya", "Kaya Oto Elektrik", "Oto Elektrik", "0532 111 22 33", "A Blok No:7"),
            ("Hasan Demir", "Demir Motor", "Motor", "0533 222 33 44", "B Blok No:12"),
            ("Ali Yıldız", "Yıldız Kaporta", "Kaporta-Boya", "0535 333 44 55", "C Blok No:3"),
            ("Fatma Öz", "Öz Fren Balata", "Fren-Balata", "0536 444 55 66", "A Blok No:21"),
            ("Murat Çelik", "Çelik Şanzıman", "Şanzıman", "0537 555 66 77", "D Blok No:9"),
        ]
        parcalar = [
            (1, "MRS-1220", "Marş motoru", "Elektrik", "Fiat Doblo 1.3 Mjet", 2, 1, 3250),
            (1, "ALT-90A", "Şarj dinamosu 90A", "Elektrik", "Renault Clio 4", 1, 2, 4100),
            (1, "AKU-72", "Akü 72 Ah", "Elektrik", "Genel", 6, 3, 2890),
            (1, "BJ-K16", "Buji takımı", "Motor", "Ford Focus 1.6", 12, 4, 640),
            (2, "TRG-115", "Triger seti", "Motor", "Fiat Egea 1.3", 3, 2, 2750),
            (2, "SCK-001", "Silindir kapak contası", "Motor", "VW Passat 1.6 TDI", 1, 2, 980),
            (2, "YGF-24", "Yağ filtresi", "Filtre-Yağ", "Toyota Corolla", 20, 5, 180),
            (2, "DVR-88", "Devirdaim pompası", "Soğutma", "Renault Megane 3", 2, 1, 1650),
            (3, "TMP-ON", "Ön tampon", "Kaporta", "Fiat Linea", 1, 1, 2400),
            (3, "FAR-SG", "Sağ far", "Elektrik", "Hyundai i20", 2, 1, 3100),
            (4, "BLT-ON", "Ön balata", "Fren", "Renault Clio 4", 8, 4, 850),
            (4, "DSK-280", "Fren diski 280mm", "Fren", "VW Golf 7", 3, 2, 1450),
            (4, "HDR-01", "Fren hidroliği DOT4", "Fren", "Genel", 1, 3, 210),
            (5, "DBR-SET", "Debriyaj seti", "Şanzıman", "Ford Transit", 2, 1, 5600),
            (5, "SNZ-YAG", "Şanzıman yağı 75W90", "Filtre-Yağ", "Genel", 10, 4, 420),
        ]
        talepler = [
            (11, 1, 2, "SATIS", "BEKLIYOR", "Müşteri bekliyor", "2026-12-10 10:15"),
            (5, 4, 1, "ODUNC", "BEKLIYOR", "Yarın iade ederim", "2026-12-11 09:40"),
            (3, 2, 1, "ODUNC", "ONAYLANDI", "Test için lazım", "2026-12-08 16:20"),
        ]
        ilanlar = [
            (3, "Opel Astra J sol ayna camı", "Isıtmalı model, acil", "2026-12-11 12:00"),
            (2, "Turbo hortumu", "Peugeot 301 1.6 HDi, 2017", "2026-12-10 08:45"),
        ]
        mesajlar = [
            (2, 1, "Usta selam, Clio'nun şarj dinamosu sende var mı?", 1, "2026-12-11 09:05"),
            (1, 2, "Bir tane kaldı, öğleden sonra gel al.", 1, "2026-12-11 09:12"),
            (2, 1, "Tamamdır, 3 gibi geliyorum.", 0, "2026-12-11 09:15"),
            (4, 1, "Balata parası hesaba yazıldı, hafta sonu öderim.", 0, "2026-12-12 17:40"),
        ]
        hareketler = [
            (4, 1, "BORC", 1700, "2 adet ön balata", "2026-12-06 11:00"),
            (4, 1, "ODEME", 1000, "Nakit", "2026-12-09 18:30"),
            (1, 2, "BORC", 2890, "1 adet akü 72 Ah", "2026-12-08 16:25"),
            (1, 3, "BORC", 640, "Buji takımı", "2026-12-04 10:00"),
        ]
        with self.baglanti:
            self.baglanti.executemany(
                "INSERT INTO ustalar (ad_soyad, dukkan_adi, uzmanlik, telefon, adres) VALUES (?, ?, ?, ?, ?)",
                ustalar)
            self.baglanti.executemany(
                "INSERT INTO parcalar (usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", parcalar)
            self.baglanti.executemany(
                "INSERT INTO talepler (parca_id, isteyen_usta_id, adet, tur, durum, aciklama, tarih) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)", talepler)
            self.baglanti.executemany(
                "INSERT INTO ilanlar (usta_id, aranan, aciklama, tarih) VALUES (?, ?, ?, ?)", ilanlar)
            self.baglanti.executemany(
                "INSERT INTO mesajlar (gonderen_usta_id, alici_usta_id, metin, okundu, tarih) "
                "VALUES (?, ?, ?, ?, ?)", mesajlar)
            self.baglanti.executemany(
                "INSERT INTO hesap_hareketleri (alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama, "
                "tarih) VALUES (?, ?, ?, ?, ?, ?)", hareketler)
