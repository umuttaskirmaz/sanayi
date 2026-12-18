# Sanayi Esnaf Sistemi

MBP 207 Görsel Programlama · Dönem Sonu Projesi · **Grup G35**

## Projenin amacı

Bir sanayi sitesindeki ustalar kendi dükkânlarının parça stoğunu tutar ve birbirlerinin
stoğunda parça arayabilir. Bulunan parça için **ödünç** ya da **satın alma** talebi gönderilir;
parçanın sahibi talebi onaylar, reddeder ya da ödünç parçanın iadesini işaretler.
Kimsede bulunamayan parçalar **Arananlar Panosu**'na ilan olarak yazılır.

## Grup üyeleri ve görev dağılımı

| Üye | Öğrenci no | GitHub kullanıcı adı | Sorumlu olduğu sınıflar / dosyalar |
|---|---|---|---|
| Umut Kadir Taşkırmaz | 20242425043 | [umuttaskirmaz](https://github.com/umuttaskirmaz) | `veritabani.py` (VeriTabani), `kayit.py` (Kayit), arayüz (`gui/`) |
| Ahmet Lezgi Özkaya | 20242425056 | _eklenecek_ | `usta.py` (Usta), `parca.py` (Parca), `ilan.py` (Ilan) |
| Esat Seyhan Tüzer | 20242425045 | [EsatSeyhanTuzer](https://github.com/EsatSeyhanTuzer) | `talep.py` (Talep, OduncTalebi, SatisTalebi), `servis.py` (SanayiServisi) |

**GitHub deposu:** https://github.com/umuttaskirmaz/sanayi

## Ekranlar

1. **Giriş** — dükkân seçimi ve yeni dükkân kaydı
2. **Panel** — parça çeşidi, stok değeri, kritik stok, onay bekleyen talepler
3. **Stoğum** — kendi parçaların için ekle / listele / güncelle / sil
4. **Sanayi Ağı** — diğer dükkânlarda parça arama ve talep gönderme
5. **Talepler** — gelen talepler (onayla / reddet / iade alındı), gönderilen talepler (geri çek)
6. **Arananlar Panosu** — ilan ver / düzenle / kaldır, ilan sahibiyle iletişim
7. **Ustalar** — dükkânlar için ekle / listele / güncelle / sil
8. Ekle/düzenle formları (ayrı pencereler)

## Kullanılan teknolojiler

- **GUI:** Tkinter + ttk (Python ile birlikte gelir)
- **Veri tabanı:** SQLite (`kod/sanayi.db`), şema ve sorgular `veritabani.sql`
- Harici kütüphane yoktur (`requirements.txt` boş).

## Kurulum ve çalıştırma

1. Python 3.10 veya üstü kurulu olmalı.
2. Projeyi PyCharm'da açın (`kod/` klasörü kaynak kök).
3. `kod/main.py` dosyasını çalıştırın.

## Dosya yapısı

```
kod/
  main.py               giriş noktası
  veritabani.py         VeriTabani: tüm SQL işlemleri (parametreli sorgular)
  kayit.py              Kayit: tüm modellerin ebeveyn sınıfı (id, boş alan kontrolü)
  usta.py               Usta(Kayit)
  parca.py              Parca(Kayit): stok düşme/ekleme, kritik mi, toplam değer
  talep.py              Talep(Kayit) → OduncTalebi, SatisTalebi
  ilan.py               Ilan(Kayit)
  servis.py             SanayiServisi: arayüzün konuştuğu iş mantığı katmanı
  gui/                  arayüz katmanı
    uygulama.py         ana pencere, ekran geçişleri
    giris_ekrani.py     giriş ekranı
    ana_ekran.py        sol menü + sayfalar
    formlar.py          ekle/düzenle pencereleri
    sayfalar/           panel, stok, ag, talepler, pano, ustalar
    tema.py, yardimci.py
veritabani.sql          CREATE TABLE, örnek INSERT, temel sorgular
ARAYUZ_SOZLESMESI.md    arayüzün çağırdığı servis metotları
```

## Sınıflar ve OOP

| Sınıf | Görevi |
|---|---|
| `Kayit` | Ebeveyn sınıf: `id` ve ortak `bos_olamaz()` doğrulaması |
| `Usta` | Dükkân bilgileri; `@property` ile telefon ve zorunlu alan doğrulaması |
| `Parca` | Stok kalemi; adet/fiyat/kritik seviye `@property`, `stoktan_dus()`, `stoga_ekle()`, `kritik_mi()` |
| `Talep` | Talep durum makinesi: `onayla()`, `reddet()`, `iade_et()` |
| `OduncTalebi` | `Talep`'ten türer; onaylanmış ödünç iade edilebilir |
| `SatisTalebi` | `Talep`'ten türer; `iade_et()` ezilir (override), satış iade edilemez |
| `Ilan` | Arananlar panosu ilanı; `sahibi_mi()` |
| `VeriTabani` | Bütün SQL; talep onayı ile stok değişimi tek transaction |
| `SanayiServisi` | Satırları nesneye çevirir, iş kurallarını uygular, hata durumunda `ValueError` |

Kalıtım: `Kayit → Usta, Parca, Talep, Ilan` ve `Talep → OduncTalebi, SatisTalebi`.

## Veri tabanı

4 tablo: `ustalar`, `parcalar`, `talepler`, `ilanlar`.

- `parcalar.usta_id → ustalar.id`
- `talepler.parca_id → parcalar.id`, `talepler.isteyen_usta_id → ustalar.id`
- `ilanlar.usta_id → ustalar.id`

## Yapay Zekâ Kullanım Beyanı

| Araç | Kullanıldığı iş / dosyalar |
|---|---|
| Claude (Anthropic) | **Arayüz katmanının tamamı:** `kod/gui/` altındaki tüm dosyalar (pencere yerleşimi, widget'lar, tema, formlar, sayfalar) ve `main.py`'deki arayüzü başlatan kısım. |
| Claude (Anthropic) | **Veri tabanı şeması desteği:** `veritabani.sql` içindeki tablo tasarımı, kısıtlar, örnek veri ve SQL sorgu sözdizimi. |
| Claude (Anthropic) | **Back end:** `veritabani.py`, `kayit.py`, `usta.py`, `parca.py`, `talep.py`, `ilan.py`, `servis.py` (sınıflar, kalıtım, doğrulama, iş kuralları). Ders sorumlusunun izniyle kullanılmıştır. |
| Claude (Anthropic) | **Dokümantasyon:** bu README ve `ARAYUZ_SOZLESMESI.md`. |

Grup üyeleri YZ'nin ürettiği kodu satır satır inceleyip test etmiş, sorumlu oldukları
sınıfları kendi GitHub hesaplarından yüklemiştir. Her üye kendi sınıfını sunumda
açıklayabilecek şekilde çalışmıştır.
