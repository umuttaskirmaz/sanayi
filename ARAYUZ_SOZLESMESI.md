# Arayüz Sözleşmesi — GUI'nin SanayiServisi'nden çağırdığı metotlar

Arayüz (`kod/gui/`) yalnızca `SanayiServisi` nesnesiyle konuşur (`kod/servis.py`).
Bütün çağrılar **anahtar kelimeli argümanlarla** yapılır (`servis.parca_sil(parca_id=5)`).
İş kuralı bozulunca servis `ValueError("Türkçe mesaj")` fırlatır; arayüz bunu `gui/ortak.py`
içindeki `guvenli()` ile yakalayıp uyarı penceresinde gösterir.

## Ustalar
| Metot | Döndürür |
|---|---|
| `usta_listele()` | `[Usta]` |
| `usta_ekle(dukkan_adi, ad_soyad, uzmanlik, telefon, adres)` | `Usta` |
| `usta_guncelle(usta_id, dukkan_adi, ad_soyad, uzmanlik, telefon, adres)` | `Usta` |
| `usta_sil(usta_id)` | – |

## Parçalar
| Metot | Döndürür |
|---|---|
| `parca_listele(usta_id)` | `[Parca]` |
| `parca_ekle(usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat)` | `Parca` |
| `parca_guncelle(parca_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat)` | `Parca` |
| `parca_sil(parca_id)` | – |
| `kritik_parcalar(usta_id)` | `[Parca]` |
| `stok_degeri(usta_id)` | `float` |
| `parca_ara(metin, kategori, haric_usta_id)` | `[Parca]` (sahibinin `dukkan_adi`, `telefon` bilgisiyle) |

## Ayırtmalar (talepler)
| Metot | Döndürür |
|---|---|
| `talep_olustur(isteyen_usta_id, parca_id, adet, tur, aciklama)` | `OduncTalebi` / `SatisTalebi` |
| `gelen_talepler(usta_id)` / `giden_talepler(usta_id)` | `[Talep]` |
| `talep_onayla(talep_id)` | stok düşer; satışsa otomatik borç kaydı |
| `talep_reddet(talep_id)` | – |
| `talep_iade_et(talep_id)` | sadece onaylanmış ödünç; stok geri eklenir |
| `talep_sil(talep_id, usta_id)` | sadece isteyen, onaylanmamış istek |

`tur`: `"ODUNC"` / `"SATIS"` · `durum`: `"BEKLIYOR"`, `"ONAYLANDI"`, `"REDDEDILDI"`, `"IADE_EDILDI"`

## Mesajlar
| Metot | Döndürür |
|---|---|
| `mesaj_gonder(gonderen_usta_id, alici_usta_id, metin)` | `Mesaj` |
| `konusmalar(usta_id)` | `[Konusma]` (son mesajı en yeni olan önce) |
| `konusma_mesajlari(usta_id, diger_usta_id)` | `[Mesaj]`; gelenler okundu sayılır |
| `okunmamis_mesaj_sayisi(usta_id)` | `int` |
| `mesaj_sil(mesaj_id, usta_id)` | sadece gönderen silebilir |

## Hesaplar
| Metot | Döndürür |
|---|---|
| `cari_hesaplar(usta_id)` | `[CariHesap]` |
| `cari_hesap(usta_id, diger_usta_id)` | `CariHesap` |
| `hesap_toplamlari(usta_id)` | `(toplam_alacak, toplam_borc)` |
| `hareket_ekle(usta_id, diger_usta_id, islem, tutar, aciklama)` | `BorcKaydi` / `OdemeKaydi` |
| `hareket_guncelle(hareket_id, usta_id, tutar, aciklama)` | otomatik (satış) kayıtları değiştirilemez |
| `hareket_sil(hareket_id, usta_id)` | aynı kural |

`islem`: `"BORC_YAZ"`, `"ODEME_ALDIM"`, `"BORCLANDIM"`, `"ODEME_YAPTIM"`.
Ödeme, kalan borçtan fazla olamaz.

## Arananlar Panosu
| Metot | Döndürür |
|---|---|
| `ilan_listele()` | `[Ilan]` |
| `ilan_ekle(usta_id, aranan, aciklama)` | `Ilan` |
| `ilan_guncelle(ilan_id, usta_id, aranan, aciklama)` | sadece ilan sahibi |
| `ilan_sil(ilan_id, usta_id)` | sadece ilan sahibi |
