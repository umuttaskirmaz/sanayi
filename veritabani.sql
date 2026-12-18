-- =====================================================================
--  SANAYİ ESNAF SİSTEMİ — veri tabanı şeması, örnek veri ve temel sorgular (SQLite)
--  Not: SQLite'ta yabancı anahtarlar her bağlantıda açılmalıdır:
--       PRAGMA foreign_keys = ON;
-- =====================================================================

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- 1) TABLOLAR
-- ---------------------------------------------------------------------

-- Sanayideki her dükkân / usta
CREATE TABLE IF NOT EXISTS ustalar (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad    TEXT    NOT NULL,
    dukkan_adi  TEXT    NOT NULL UNIQUE,
    uzmanlik    TEXT    NOT NULL,
    telefon     TEXT    NOT NULL,
    adres       TEXT
);

-- Her dükkânın kendi stoğundaki parçalar (ustalar 1 — N parcalar)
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
    UNIQUE (usta_id, kod)                 -- aynı dükkânda aynı kod iki kez olmaz
);

-- Dükkânlar arası parça talebi (ödünç / satış)
-- Veren dükkân parçanın sahibidir, bu yüzden ayrıca tutulmaz (parcalar.usta_id).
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

-- Arananlar panosu: kimsede bulunamayan parça ilanları
CREATE TABLE IF NOT EXISTS ilanlar (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    usta_id   INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    aranan    TEXT    NOT NULL,
    aciklama  TEXT,
    tarih     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- Esnaf arası mesajlaşma
CREATE TABLE IF NOT EXISTS mesajlar (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    gonderen_usta_id  INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    alici_usta_id     INTEGER NOT NULL REFERENCES ustalar(id) ON DELETE CASCADE,
    metin             TEXT    NOT NULL,
    okundu            INTEGER NOT NULL DEFAULT 0 CHECK (okundu IN (0, 1)),
    tarih             TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    CHECK (gonderen_usta_id <> alici_usta_id)
);

-- Esnaf arası cari hesap: BORC = borçlu, alacaklıya borçlandı; ODEME = borçlu, alacaklıya ödedi.
-- Satış ayırtması onaylanınca talep_id dolu bir BORC kaydı otomatik eklenir.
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

CREATE INDEX IF NOT EXISTS ix_parcalar_usta   ON parcalar(usta_id);
CREATE INDEX IF NOT EXISTS ix_talepler_parca  ON talepler(parca_id);
CREATE INDEX IF NOT EXISTS ix_talepler_isteyen ON talepler(isteyen_usta_id);

-- ---------------------------------------------------------------------
-- 2) ÖRNEK VERİ (hayali dükkânlar)
-- ---------------------------------------------------------------------

INSERT INTO ustalar (ad_soyad, dukkan_adi, uzmanlik, telefon, adres) VALUES
 ('Mehmet Kaya',   'Kaya Oto Elektrik',  'Oto Elektrik',  '0532 111 22 33', 'A Blok No:7'),
 ('Hasan Demir',   'Demir Motor',        'Motor',         '0533 222 33 44', 'B Blok No:12'),
 ('Ali Yıldız',    'Yıldız Kaporta',     'Kaporta-Boya',  '0535 333 44 55', 'C Blok No:3'),
 ('Fatma Öz',      'Öz Fren Balata',     'Fren-Balata',   '0536 444 55 66', 'A Blok No:21'),
 ('Murat Çelik',   'Çelik Şanzıman',     'Şanzıman',      '0537 555 66 77', 'D Blok No:9');

INSERT INTO parcalar (usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat) VALUES
 (1, 'MRS-1220', 'Marş motoru',            'Elektrik',   'Fiat Doblo 1.3 Mjet',  2, 1, 3250.00),
 (1, 'ALT-90A',  'Şarj dinamosu 90A',      'Elektrik',   'Renault Clio 4',       1, 2, 4100.00),
 (1, 'AKU-72',   'Akü 72 Ah',              'Elektrik',   'Genel',                6, 3, 2890.00),
 (1, 'BJ-K16',   'Buji takımı',            'Motor',      'Ford Focus 1.6',      12, 4,  640.00),
 (2, 'TRG-115',  'Triger seti',            'Motor',      'Fiat Egea 1.3',        3, 2, 2750.00),
 (2, 'SCK-001',  'Silindir kapak contası', 'Motor',      'VW Passat 1.6 TDI',    1, 2,  980.00),
 (2, 'YGF-24',   'Yağ filtresi',           'Filtre-Yağ', 'Toyota Corolla',      20, 5,  180.00),
 (2, 'DVR-88',   'Devirdaim pompası',      'Soğutma',    'Renault Megane 3',     2, 1, 1650.00),
 (3, 'TMP-ON',   'Ön tampon',              'Kaporta',    'Fiat Linea',           1, 1, 2400.00),
 (3, 'FAR-SG',   'Sağ far',                'Elektrik',   'Hyundai i20',          2, 1, 3100.00),
 (4, 'BLT-ON',   'Ön balata',              'Fren',       'Renault Clio 4',       8, 4,  850.00),
 (4, 'DSK-280',  'Fren diski 280mm',       'Fren',       'VW Golf 7',            3, 2, 1450.00),
 (4, 'HDR-01',   'Fren hidroliği DOT4',    'Fren',       'Genel',                1, 3,  210.00),
 (5, 'DBR-SET',  'Debriyaj seti',          'Şanzıman',   'Ford Transit',         2, 1, 5600.00),
 (5, 'SNZ-YAG',  'Şanzıman yağı 75W90',    'Filtre-Yağ', 'Genel',               10, 4,  420.00);

INSERT INTO talepler (parca_id, isteyen_usta_id, adet, tur, durum, aciklama, tarih) VALUES
 (11, 1, 2, 'SATIS', 'BEKLIYOR',  'Müşteri bekliyor',          '2026-12-10 10:15'),
 (5,  4, 1, 'ODUNC', 'BEKLIYOR',  'Yarın iade ederim',          '2026-12-11 09:40'),
 (3,  2, 1, 'ODUNC', 'ONAYLANDI', 'Test için lazım',            '2026-12-08 16:20'),
 (7,  5, 4, 'SATIS', 'REDDEDILDI', NULL,                        '2026-12-05 11:05'),
 (12, 3, 1, 'ODUNC', 'IADE_EDILDI', 'Ölçü kontrolü',            '2026-12-01 14:30');

INSERT INTO ilanlar (usta_id, aranan, aciklama, tarih) VALUES
 (3, 'Opel Astra J sol ayna camı',  'Isıtmalı model, acil',          '2026-12-11 12:00'),
 (2, 'Turbo hortumu',               'Peugeot 301 1.6 HDi, 2017',     '2026-12-10 08:45'),
 (1, 'Cam kaldırma motoru',          'Doblo sağ ön',                  '2026-12-09 17:10');

INSERT INTO mesajlar (gonderen_usta_id, alici_usta_id, metin, okundu, tarih) VALUES
 (2, 1, 'Usta selam, Clio''nun şarj dinamosu sende var mı?', 1, '2026-12-11 09:05'),
 (1, 2, 'Bir tane kaldı, öğleden sonra gel al.',               1, '2026-12-11 09:12'),
 (2, 1, 'Tamamdır, 3 gibi geliyorum.',                         0, '2026-12-11 09:15'),
 (4, 1, 'Balata parası hesaba yazıldı, hafta sonu öderim.',    0, '2026-12-12 17:40');

INSERT INTO hesap_hareketleri (alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama, tarih) VALUES
 (4, 1, 'BORC',  1700, '2 adet ön balata',  '2026-12-06 11:00'),
 (4, 1, 'ODEME', 1000, 'Nakit',             '2026-12-09 18:30'),
 (1, 2, 'BORC',  2890, '1 adet akü 72 Ah',  '2026-12-08 16:25'),
 (1, 3, 'BORC',   640, 'Buji takımı',       '2026-12-04 10:00');

-- ---------------------------------------------------------------------
-- 3) UYGULAMANIN KULLANDIĞI TEMEL SORGULAR  (? = parametre)
--    Sorgular her zaman parametreli çalıştırılır, string birleştirme yapılmaz.
-- ---------------------------------------------------------------------

-- [USTA] Listele
SELECT id, ad_soyad, dukkan_adi, uzmanlik, telefon, adres FROM ustalar ORDER BY dukkan_adi;
-- [USTA] Ekle
-- INSERT INTO ustalar (ad_soyad, dukkan_adi, uzmanlik, telefon, adres) VALUES (?, ?, ?, ?, ?);
-- [USTA] Güncelle
-- UPDATE ustalar SET ad_soyad = ?, dukkan_adi = ?, uzmanlik = ?, telefon = ?, adres = ? WHERE id = ?;
-- [USTA] Sil  (parçaları, talepleri, ilanları CASCADE ile silinir)
-- DELETE FROM ustalar WHERE id = ?;

-- [PARÇA] Bir dükkânın stoğu
-- SELECT * FROM parcalar WHERE usta_id = ? ORDER BY ad;
-- [PARÇA] Ekle
-- INSERT INTO parcalar (usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat)
-- VALUES (?, ?, ?, ?, ?, ?, ?, ?);
-- [PARÇA] Güncelle
-- UPDATE parcalar SET kod = ?, ad = ?, kategori = ?, uyumlu_arac = ?, adet = ?, min_stok = ?, fiyat = ?
-- WHERE id = ?;
-- [PARÇA] Sil
-- DELETE FROM parcalar WHERE id = ?;
-- [PARÇA] Kritik stok
-- SELECT * FROM parcalar WHERE usta_id = ? AND adet <= min_stok ORDER BY adet;
-- [PARÇA] Stok değeri
-- SELECT COALESCE(SUM(adet * fiyat), 0) FROM parcalar WHERE usta_id = ?;

-- [AĞ] Diğer dükkânlarda parça ara (metin ad/kod/araçta aranır, kategori isteğe bağlı)
-- SELECT p.*, u.dukkan_adi, u.ad_soyad, u.telefon
-- FROM parcalar p JOIN ustalar u ON u.id = p.usta_id
-- WHERE p.usta_id <> ? AND p.adet > 0
--   AND (p.ad LIKE ? OR p.kod LIKE ? OR p.uyumlu_arac LIKE ?)      -- ? = '%metin%'
--   AND (? IS NULL OR p.kategori = ?)
-- ORDER BY p.ad;

-- [TALEP] Oluştur
-- INSERT INTO talepler (parca_id, isteyen_usta_id, adet, tur, aciklama) VALUES (?, ?, ?, ?, ?);
-- [TALEP] Dükkâna gelen talepler (parçanın sahibi = ben)
-- SELECT t.*, p.ad AS parca_ad, p.kod AS parca_kod,
--        i.dukkan_adi AS isteyen_dukkan, v.dukkan_adi AS veren_dukkan, p.usta_id AS veren_usta_id
-- FROM talepler t
-- JOIN parcalar p ON p.id = t.parca_id
-- JOIN ustalar  i ON i.id = t.isteyen_usta_id
-- JOIN ustalar  v ON v.id = p.usta_id
-- WHERE p.usta_id = ?
-- ORDER BY t.tarih DESC;
-- [TALEP] Dükkânın gönderdiği talepler: aynı sorgu, WHERE t.isteyen_usta_id = ?
-- [TALEP] Durum değiştir
-- UPDATE talepler SET durum = ? WHERE id = ?;
-- [TALEP] Onaylanınca veren dükkânın stoğundan düş
-- UPDATE parcalar SET adet = adet - ? WHERE id = ?;
-- [TALEP] Ödünç iade alınınca stoğa geri ekle
-- UPDATE parcalar SET adet = adet + ? WHERE id = ?;
-- [TALEP] Sil
-- DELETE FROM talepler WHERE id = ?;

-- [İLAN] Listele (en yeni üstte)
-- SELECT il.*, u.dukkan_adi, u.telefon FROM ilanlar il JOIN ustalar u ON u.id = il.usta_id
-- ORDER BY il.tarih DESC;
-- [İLAN] Ekle / Güncelle / Sil
-- INSERT INTO ilanlar (usta_id, aranan, aciklama) VALUES (?, ?, ?);
-- UPDATE ilanlar SET aranan = ?, aciklama = ? WHERE id = ?;
-- DELETE FROM ilanlar WHERE id = ?;

-- [MESAJ] Gönder
-- INSERT INTO mesajlar (gonderen_usta_id, alici_usta_id, metin) VALUES (?, ?, ?);
-- [MESAJ] İki dükkân arasındaki konuşma (eskiden yeniye)
-- SELECT * FROM mesajlar
-- WHERE (gonderen_usta_id = ? AND alici_usta_id = ?) OR (gonderen_usta_id = ? AND alici_usta_id = ?)
-- ORDER BY tarih, id;
-- [MESAJ] Konuşma açılınca gelen mesajları okundu yap
-- UPDATE mesajlar SET okundu = 1 WHERE alici_usta_id = ? AND gonderen_usta_id = ?;
-- [MESAJ] Sil
-- DELETE FROM mesajlar WHERE id = ?;

-- [HESAP] Bir dükkânın tüm hareketleri (dükkân adlarıyla)
-- SELECT h.*, a.dukkan_adi AS alacakli_dukkan, b.dukkan_adi AS borclu_dukkan
-- FROM hesap_hareketleri h
-- JOIN ustalar a ON a.id = h.alacakli_usta_id
-- JOIN ustalar b ON b.id = h.borclu_usta_id
-- WHERE h.alacakli_usta_id = ? OR h.borclu_usta_id = ?
-- ORDER BY h.tarih DESC;
-- [HESAP] Hareket ekle / güncelle / sil
-- INSERT INTO hesap_hareketleri (alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama) VALUES (?, ?, ?, ?, ?);
-- UPDATE hesap_hareketleri SET tutar = ?, aciklama = ? WHERE id = ?;
-- DELETE FROM hesap_hareketleri WHERE id = ?;
-- [HESAP] Satış onayı: üç işlem tek transaction içinde
-- BEGIN;
--   UPDATE talepler SET durum = 'ONAYLANDI' WHERE id = ?;
--   UPDATE parcalar SET adet = ? WHERE id = ?;
--   INSERT INTO hesap_hareketleri (alacakli_usta_id, borclu_usta_id, tur, tutar, aciklama, talep_id)
--   VALUES (?, ?, 'BORC', ?, ?, ?);
-- COMMIT;
-- [HESAP] İki dükkân arasındaki bakiye (+ ise ikinci dükkân birinciye borçlu)
-- SELECT COALESCE(SUM(CASE
--          WHEN alacakli_usta_id = ? AND tur = 'BORC'  THEN  tutar
--          WHEN alacakli_usta_id = ? AND tur = 'ODEME' THEN -tutar
--          WHEN borclu_usta_id   = ? AND tur = 'BORC'  THEN -tutar
--          ELSE tutar END), 0)
-- FROM hesap_hareketleri
-- WHERE (alacakli_usta_id = ? AND borclu_usta_id = ?) OR (alacakli_usta_id = ? AND borclu_usta_id = ?);
