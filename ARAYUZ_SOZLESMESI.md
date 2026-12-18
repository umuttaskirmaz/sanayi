# Arayüz Sözleşmesi — GUI'nin back end'den beklediği metotlar

Arayüz (`kod/gui/`) **tek bir servis nesnesiyle** konuşur: `main.py` içinde
`SanayiServisi(vt)` olarak oluşturulan nesne (`kod/servis.py`). Bu dosya
**hangi metot adı, hangi parametre, ne döndürür** sorusunu cevaplar.

## Genel kurallar

- Arayüz bütün metotları **anahtar kelimeli argümanlarla** çağırır
  (`servis.parca_sil(parca_id=5)`). Parametre adları aşağıdakiyle aynı olmalı.
- Liste döndüren metotlar bir **liste** döndürür. Listedeki her kayıt şunlardan biri olabilir;
  arayüz üçünü de okur:
  - `dict` → `{"id": 1, "ad": "..."}`
  - `sqlite3.Row`
  - kendi model nesneniz → alan adları **attribute veya `@property`** olarak erişilebilir olmalı
    (`parca.ad`, `parca.adet` ...)
- **İş kuralı ihlalinde `ValueError("Türkçe, anlaşılır mesaj")` fırlatın.** Arayüz bunu
  yakalar ve mesajı kullanıcıya uyarı penceresinde gösterir. `sqlite3.Error` da yakalanır.
- Form yalnızca biçimi denetler: zorunlu alan boş mu, sayı alanı sayı mı. **`int`/`float`
  dönüşümü yapılmış** değerler gelir. Geri kalan bütün doğrulama (negatif adet, yetersiz
  stok, telefon biçimi, kendi parçasını isteme vb.) sizin işinizdir.
- Henüz yazmadığınız bir metot `NotImplementedError` fırlatırsa arayüz "Henüz hazır değil"
  der, çökmez. Geliştirirken işinize yarar.

## Kayıt alanları

| Kayıt | Alanlar |
|---|---|
| **Usta** | `id, ad_soyad, dukkan_adi, uzmanlik, telefon, adres` |
| **Parça** | `id, usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat` |
| **Parça (arama sonucu)** | Parça alanları + `dukkan_adi, ad_soyad, telefon` (sahibi olan dükkânın) |
| **Talep** | `id, parca_id, parca_ad, parca_kod, isteyen_usta_id, isteyen_dukkan, veren_usta_id, veren_dukkan, adet, tur, durum, aciklama, tarih` |
| **İlan** | `id, usta_id, dukkan_adi, telefon, aranan, aciklama, tarih` |

Sabit değerler:
- `tur`: `"ODUNC"` veya `"SATIS"`
- `durum`: `"BEKLIYOR"`, `"ONAYLANDI"`, `"REDDEDILDI"`, `"IADE_EDILDI"`

## Metotlar

### Ustalar (Giriş ekranı, Ustalar sayfası)
| Metot | Döndürür |
|---|---|
| `usta_listele()` | Usta listesi |
| `usta_ekle(dukkan_adi, ad_soyad, uzmanlik, telefon, adres)` | önemsiz |
| `usta_guncelle(usta_id, dukkan_adi, ad_soyad, uzmanlik, telefon, adres)` | önemsiz |
| `usta_sil(usta_id)` | önemsiz |

### Parçalar (Stoğum, Panel)
| Metot | Döndürür |
|---|---|
| `parca_listele(usta_id)` | O dükkânın parça listesi |
| `parca_ekle(usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat)` | önemsiz |
| `parca_guncelle(parca_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat)` | önemsiz |
| `parca_sil(parca_id)` | önemsiz |
| `kritik_parcalar(usta_id)` | Kritik seviyedeki parçalar (kritik tanımı sizin) |
| `stok_degeri(usta_id)` | Sayı (₺) |

### Sanayi Ağı
| Metot | Döndürür |
|---|---|
| `parca_ara(metin, kategori, haric_usta_id)` | Arama sonucu listesi. `metin` boş string olabilir (= hepsi), `kategori` `None` olabilir (= tüm kategoriler). `haric_usta_id` aktif dükkândır; kendi parçaları sonuçta çıkmamalı. |

### Talepler (Sanayi Ağı, Talepler, Panel)
| Metot | Döndürür |
|---|---|
| `talep_olustur(isteyen_usta_id, parca_id, adet, tur, aciklama)` | önemsiz |
| `gelen_talepler(usta_id)` | Parçası bu dükkâna ait talepler |
| `giden_talepler(usta_id)` | Bu dükkânın gönderdiği talepler |
| `talep_onayla(talep_id)` | önemsiz |
| `talep_reddet(talep_id)` | önemsiz |
| `talep_iade_et(talep_id)` | önemsiz |
| `talep_sil(talep_id, usta_id)` | önemsiz (`usta_id` = silmek isteyen dükkân) |

### Arananlar Panosu
| Metot | Döndürür |
|---|---|
| `ilan_listele()` | İlan listesi |
| `ilan_ekle(usta_id, aranan, aciklama)` | önemsiz |
| `ilan_guncelle(ilan_id, usta_id, aranan, aciklama)` | önemsiz (`usta_id` = düzenlemek isteyen dükkân) |
| `ilan_sil(ilan_id, usta_id)` | önemsiz |

## Arayüzün kullanıcıya söylediği davranışlar

Arayüzdeki mesajlar şu davranışları varsayar; kuralları nasıl kodlayacağınız size kalmış:

- Talep onaylanınca veren dükkânın stoğundan istenen adet düşer.
- Ödünç talep "İade alındı" yapılınca adet veren dükkânın stoğuna geri eklenir.
- Parça silinince ona ait talepler de silinir; dükkân silinince parçaları, talepleri, ilanları da.
- Kendi ilanını / kendi talebini olmayan biri düzenleyip silememeli (ValueError).

## Yönergeden hatırlatma (grup projesi)

- En az **5 kendi sınıfınız** (GUI sınıfları sayılmaz), en az **1 kalıtım**, her sınıfta
  `__init__`, en az bir sınıfta `@property`/getter-setter.
- Tüm SQL tek bir sınıfta (`VeriTabani`), **parametreli** sorgularla. Şema ve sorgular
  `veritabani.sql` dosyasında hazır.
- Her üye en az bir iş mantığı sınıfını **kendi hesabından commit** ederek yazmalı.
