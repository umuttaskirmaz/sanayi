# Sanayi Esnaf Sistemi

MBP 207 Görsel Programlama · Dönem Sonu Projesi · **Grup G07**

Sanayi sitesindeki dükkânların stoklarını ortak aramaya açan; parça ayırtma, mesajlaşma ve
esnaf arası hesap takibi sunan masaüstü uygulaması.

## Grup üyeleri ve görev dağılımı

| Üye | Öğrenci no | GitHub kullanıcı adı | Sorumlu olduğu sınıflar / dosyalar |
|---|---|---|---|
| Umut Kadir Taşkırmaz | 20242425043 | [umuttaskirmaz](https://github.com/umuttaskirmaz) | `VeriTabani` (veritabani.py), `Kayit` (kayit.py), `HesapHareketi` + `BorcKaydi` + `OdemeKaydi` + `CariHesap` (hesap.py), PyQt6 arayüzü (`gui/`), `main.py` |
| Ahmet Lezgi Özkaya | 20242425056 | [LLOYD4454](https://github.com/LLOYD4454) | `Usta` (usta.py), `Parca` (parca.py), `Ilan` (ilan.py), `Mesaj` + `Konusma` (mesaj.py) |
| Esat Seyhan Tüzer | 20242425045 | [EsatSeyhanTuzer](https://github.com/EsatSeyhanTuzer) | `Talep` + `OduncTalebi` + `SatisTalebi` (talep.py), `SanayiServisi` (servis.py) |

**GitHub deposu:** https://github.com/umuttaskirmaz/sanayi

## Projenin amacı

Sanayide bir usta elinde olmayan parçayı bulmak için dükkân dükkân dolaşır, komşudan ödünç
aldığı parça unutulur, esnaf arası veresiye defterde karışır. Bu uygulama ile:

- Her dükkân kendi **stoğunu** adet, fiyat ve kritik seviyesiyle tutar.
- Diğer dükkânların stoğunda **ortak arama** yapılır.
- Bulunan parça **ödünç** ya da **satın alma** için **ayırtılır**; parçanın sahibi onaylar,
  reddeder ya da ödünç parçanın iadesini işaretler.
- Esnaf uygulama içinden **mesajlaşır**.
- **Hesap takibi:** satış ayırtması onaylanınca tutar alıcının hesabına otomatik borç yazılır;
  ödeme ve borç hareketleri elle de girilir, her dükkânla bakiye görülür.
- Kimsede olmayan parça **Arananlar Panosu**'na ilan olarak yazılır.

## Kullanılan teknolojiler

- **GUI:** PyQt6
- **Veri tabanı:** SQLite (`kod/sanayi.db`, ilk çalıştırmada örnek verilerle kendiliğinden oluşur)
- **Dil:** Python 3.10+

## Kurulum ve çalıştırma

1. Projeyi PyCharm'da açın; `kod` klasörüne sağ tıklayıp **Mark Directory as → Sources Root** deyin.
2. PyCharm'ın önerdiği **Install requirements** uyarısını kabul edin
   (ya da terminalde `pip install -r kod/requirements.txt`).
3. `kod/main.py` dosyasını çalıştırın.
4. Giriş ekranında bir dükkân seçip **Giriş yap** deyin (örn. *Kaya Oto Elektrik*).

Veri tabanını sıfırlamak için `kod/sanayi.db` dosyasını silmeniz yeterlidir.

## Ekranlar

| # | Ekran | İşlevi |
|---|---|---|
| – | Açılış (intro) | Dönen dişli logo, yükleme çubuğu; tıklanınca geçilir |
| 1 | Giriş | Dükkân seçimi, yeni dükkân kaydı |
| 2 | Panel | Parça çeşidi, stok değeri, kritik stok, bekleyen ayırtma, toplam alacak/borç |
| 3 | Stoğum | Kendi parçalarını ekle / listele / düzenle / sil, süz |
| 4 | Parça Ara / Ayırt | Diğer dükkânlarda arama, ayırtma isteği, dükkâna mesaj |
| 5 | Ayırtmalar | Gelen istekleri onayla / reddet / iade al; gönderilen isteği geri çek |
| 6 | Mesajlar | Konuşma listesi, sohbet, yeni mesaj, kendi mesajını silme |
| 7 | Hesaplar | Dükkân bazında bakiye, hareketler, borç/ödeme ekle / düzenle / sil |
| 8 | Arananlar Panosu | İlan ver / düzenle / kaldır, ilan sahibine yaz |
| 9 | Esnaf Rehberi | Dükkânları ekle / listele / düzenle / sil |
| – | Giriş animasyonu | Girişten sonra ana ekran açılırken pistonlu, dişlili motor animasyonu |
| – | Detay pencereleri | Ayırtma isteği, ilan ve parçanın tamamı (uzun notlar dahil) ve işlemleri tek pencerede |
| – | Form pencereleri | Parça, dükkân, ayırtma, ilan ve hesap hareketi formları |

## Sınıflar ve OOP

| Sınıf | Dosya | Görevi |
|---|---|---|
| `Kayit` | kayit.py | Ebeveyn sınıf: `id` ve ortak `bos_olamaz()` doğrulaması |
| `Usta` | usta.py | Dükkân; `@property` ile telefon ve zorunlu alan doğrulaması |
| `Parca` | parca.py | Stok kalemi; `stoktan_dus()`, `stoga_ekle()`, `kritik_mi()`, `toplam_deger()` |
| `Ilan` | ilan.py | Arananlar panosu ilanı; `sahibi_mi()` |
| `Mesaj` | mesaj.py | Tek mesaj; uzunluk/boşluk doğrulaması, `benden_mi()`, `karsi_taraf()` |
| `Konusma` | mesaj.py | Bir dükkânla mesajlaşmanın özeti (son mesaj, okunmamış sayısı) |
| `Talep` | talep.py | Ayırtma isteği; durum geçişleri `onayla()`, `reddet()`, `iade_et()` |
| `OduncTalebi` | talep.py | `Talep`'ten türer; onaylanmış ödünç iade edilebilir |
| `SatisTalebi` | talep.py | `Talep`'ten türer; iade edilemez, onayda borç oluşturur |
| `HesapHareketi` | hesap.py | Cari hesap satırı; `etkisi()` ile bakiyeye etkisini hesaplar |
| `BorcKaydi` / `OdemeKaydi` | hesap.py | `HesapHareketi`'nden türer; bakiyeye ters yönde etki eder |
| `CariHesap` | hesap.py | Bir dükkânla olan hareketler ve `bakiye` |
| `VeriTabani` | veritabani.py | Bütün SQL; parametreli sorgular, transaction'lar |
| `SanayiServisi` | servis.py | Arayüzün konuştuğu tek sınıf; iş kuralları, hata durumunda `ValueError` |

Kalıtım: `Kayit → Usta, Parca, Ilan, Mesaj, Talep, HesapHareketi`,
`Talep → OduncTalebi, SatisTalebi`, `HesapHareketi → BorcKaydi, OdemeKaydi`.
Ayrıntılı UML: `sinif_diyagrami.pdf` (aynısı `sinif_diyagrami.png`).

## Veri tabanı

6 tablo, 9 yabancı anahtar: `ustalar`, `parcalar`, `talepler`, `ilanlar`, `mesajlar`,
`hesap_hareketleri`. PK / FK / NOT NULL / UNIQUE / CHECK kısıtları vardır, silmeler
`ON DELETE CASCADE` ile tutarlı yapılır. Talep onayı + stok düşme + borç kaydı tek
transaction içindedir. Şema, örnek veri ve temel sorgular: `veritabani.sql`.

## Dosya yapısı

```
kod/
  main.py               giriş noktası
  requirements.txt      PyQt6
  veritabani.py         VeriTabani
  kayit.py, usta.py, parca.py, ilan.py, mesaj.py, talep.py, hesap.py   model sınıfları
  servis.py             SanayiServisi
  gui/                  PyQt6 arayüzü
    uygulama.py         QApplication, intro → giriş → ana pencere geçişleri
    intro.py            açılış animasyonu
    cizim.py            QPainter ile çizilen logo, ikonlar, dişli ve motor animasyonu
    giris_penceresi.py  giriş penceresi
    ana_pencere.py      sol menü + sayfalar
    ortak.py            tablo, kart, form ve detay penceresi, bildirim balonu, hata gösterme
    alanlar.py          form alan tanımları
    stil.py             renkler ve QSS
    sayfalar/           panel, stok, ag, talepler, mesajlar, hesaplar, pano, ustalar
veritabani.sql          CREATE TABLE, örnek INSERT, temel sorgular
sinif_diyagrami.pdf     UML sınıf diyagramı (PNG kopyası: sinif_diyagrami.png)
ekran_goruntuleri.pdf   her ekranın görüntüsü ve açıklaması
sunum.pdf               ders sunumu (teslim zip'inde düzenlenebilir sunum.pptx de var)
commit_gecmisi.pdf      GitHub Commits ve Insights → Contributors sayfaları
ARAYUZ_SOZLESMESI.md    arayüzün çağırdığı servis metotları
```

## Yapay Zekâ Kullanım Beyanı

Ders sorumlusunun izniyle yapay zekâ kullanılmıştır. Çalışma şu sırayla yürüdü:

1. **Önce kendi kalıplarımız:** Proje fikrini, ekranları, sınıfların ve tabloların ilk
   kalıplarını (hangi sınıfların olacağı, alanları, aralarındaki ilişkiler) grup olarak
   kendimiz çıkardık ve bu kalıpları doldurmaya başladık.
2. **Sonra YZ desteği:** Ders sorumlusu back end kuralını esnetip yapay zekânın aşırıya
   kaçmadan kullanılabileceğini söyledikten sonra Claude'dan destek aldık. Hangi iş ve
   dosyalarda kullanıldığı aşağıdaki tabloda yazılıdır.
3. **Öğrenerek ilerleme:** Claude kodu yazarken ve düzeltirken her adımın ne işe yaradığını
   açıkladı; çalışmayı birlikte, öğrenerek yürüttük.

| Araç | Kullanıldığı iş / dosyalar |
|---|---|
| Claude (Anthropic) | **Arayüz:** `kod/gui/` altındaki tüm dosyalar (PyQt6 pencereleri, sayfalar, formlar, detay pencereleri, stil, açılış ve motor animasyonları, logo ve ikon çizimleri). |
| Claude (Anthropic) | **Back end:** `veritabani.py`, `kayit.py`, `usta.py`, `parca.py`, `ilan.py`, `mesaj.py`, `talep.py`, `hesap.py`, `servis.py`, `main.py` (sınıflar, kalıtım, doğrulama, iş kuralları). |
| Claude (Anthropic) | **Veri tabanı:** tablo tasarımı, kısıtlar, örnek veri ve `veritabani.sql`. |
| Claude (Anthropic) | **Dokümantasyon:** README, `ARAYUZ_SOZLESMESI.md`, `sinif_diyagrami.pdf`, `ekran_goruntuleri.pdf`, `sunum.pdf` / `sunum.pptx`; `commit_gecmisi.pdf` GitHub sayfalarının PDF'e basılmasıyla oluşturuldu. |

Grup üyeleri üretilen kodu satır satır inceleyip çalıştırarak test etmiş, sorumlu oldukları
sınıfları kendi GitHub hesaplarından yüklemiştir (Ahmet ve Esat dosyalarını GitHub sitesinden
yükledi; ana dizine düşen dosyalar sonradan `kod/` klasörüne taşındı). Her üye kendi sınıflarını sunumda
açıklayabilecek şekilde çalışmıştır.
