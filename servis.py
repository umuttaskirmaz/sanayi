"""SanayiServisi: arayüzün konuştuğu tek sınıf.
Veri tabanından gelen satırları nesnelere çevirir, iş kurallarını uygular,
kural bozulursa ValueError fırlatır (arayüz bu mesajı kullanıcıya gösterir)."""
import sqlite3

from usta import Usta
from parca import Parca
from talep import Talep, OduncTalebi, SatisTalebi
from ilan import Ilan
from mesaj import Mesaj, Konusma
from hesap import HesapHareketi, BorcKaydi, OdemeKaydi, CariHesap

# Hesaplar ekranındaki dört işlem: (hareket sınıfı, ben alacaklı mıyım?)
HESAP_ISLEMLERI = {
    "BORC_YAZ": (BorcKaydi, True),        # karşı taraf bana borçlandı
    "ODEME_ALDIM": (OdemeKaydi, True),    # karşı taraf bana ödedi
    "BORCLANDIM": (BorcKaydi, False),     # ben karşı tarafa borçlandım
    "ODEME_YAPTIM": (OdemeKaydi, False),  # ben karşı tarafa ödedim
}


class SanayiServisi:
    def __init__(self, veri_tabani):
        self.vt = veri_tabani

    # ---------- yardımcılar ----------
    def _usta_bul(self, usta_id):
        satir = self.vt.usta_getir(usta_id)
        if satir is None:
            raise ValueError("Dükkân bulunamadı.")
        return Usta.satirdan(satir)

    def _parca_bul(self, parca_id):
        satir = self.vt.parca_getir(parca_id)
        if satir is None:
            raise ValueError("Parça bulunamadı, silinmiş olabilir.")
        return Parca.satirdan(satir)

    def _talep_bul(self, talep_id):
        satir = self.vt.talep_getir(talep_id)
        if satir is None:
            raise ValueError("Talep bulunamadı.")
        return Talep.satirdan(satir)

    def _ilan_bul(self, ilan_id):
        satir = self.vt.ilan_getir(ilan_id)
        if satir is None:
            raise ValueError("İlan bulunamadı.")
        return Ilan.satirdan(satir)

    # ---------- ustalar ----------
    def usta_listele(self):
        return [Usta.satirdan(satir) for satir in self.vt.usta_listele()]

    def usta_ekle(self, dukkan_adi, ad_soyad, uzmanlik, telefon, adres):
        usta = Usta(ad_soyad, dukkan_adi, uzmanlik, telefon, adres)
        try:
            usta.id = self.vt.usta_ekle(usta.ad_soyad, usta.dukkan_adi, usta.uzmanlik,
                                        usta.telefon, usta.adres)
        except sqlite3.IntegrityError:
            raise ValueError(f"“{usta.dukkan_adi}” adında bir dükkân zaten kayıtlı.")
        return usta

    def usta_guncelle(self, usta_id, dukkan_adi, ad_soyad, uzmanlik, telefon, adres):
        usta = self._usta_bul(usta_id)
        usta.dukkan_adi = dukkan_adi
        usta.ad_soyad = ad_soyad
        usta.uzmanlik = uzmanlik
        usta.telefon = telefon
        usta.adres = adres or ""
        try:
            self.vt.usta_guncelle(usta.id, usta.ad_soyad, usta.dukkan_adi, usta.uzmanlik,
                                  usta.telefon, usta.adres)
        except sqlite3.IntegrityError:
            raise ValueError(f"“{usta.dukkan_adi}” adında başka bir dükkân var.")
        return usta

    def usta_sil(self, usta_id):
        self._usta_bul(usta_id)
        self.vt.usta_sil(usta_id)

    # ---------- parçalar ----------
    def parca_listele(self, usta_id):
        return [Parca.satirdan(satir) for satir in self.vt.parca_listele(usta_id)]

    def parca_ekle(self, usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat):
        parca = Parca(usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat)
        try:
            parca.id = self.vt.parca_ekle(parca.usta_id, parca.kod, parca.ad, parca.kategori,
                                          parca.uyumlu_arac, parca.adet, parca.min_stok,
                                          parca.fiyat)
        except sqlite3.IntegrityError:
            raise ValueError(f"Stoğunda {parca.kod} kodlu bir parça zaten var.")
        return parca

    def parca_guncelle(self, parca_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat):
        parca = self._parca_bul(parca_id)
        parca.kod = kod
        parca.ad = ad
        parca.kategori = kategori
        parca.uyumlu_arac = uyumlu_arac or ""
        parca.adet = adet
        parca.min_stok = min_stok
        parca.fiyat = fiyat
        try:
            self.vt.parca_guncelle(parca.id, parca.kod, parca.ad, parca.kategori,
                                   parca.uyumlu_arac, parca.adet, parca.min_stok, parca.fiyat)
        except sqlite3.IntegrityError:
            raise ValueError(f"Stoğunda {parca.kod} kodlu başka bir parça var.")
        return parca

    def parca_sil(self, parca_id):
        self._parca_bul(parca_id)
        self.vt.parca_sil(parca_id)

    def kritik_parcalar(self, usta_id):
        return [parca for parca in self.parca_listele(usta_id) if parca.kritik_mi()]

    def stok_degeri(self, usta_id):
        toplam = 0
        for parca in self.parca_listele(usta_id):
            toplam += parca.toplam_deger()
        return toplam

    def parca_ara(self, metin, kategori, haric_usta_id):
        satirlar = self.vt.parca_ara(metin.strip(), kategori, haric_usta_id)
        return [Parca.satirdan(satir) for satir in satirlar]

    # ---------- talepler ----------
    def talep_olustur(self, isteyen_usta_id, parca_id, adet, tur, aciklama):
        parca = self._parca_bul(parca_id)
        if parca.usta_id == isteyen_usta_id:
            raise ValueError("Kendi stoğundaki parçayı isteyemezsin.")
        if tur == OduncTalebi.TUR:
            talep = OduncTalebi(parca_id, isteyen_usta_id, adet, aciklama)
        elif tur == SatisTalebi.TUR:
            talep = SatisTalebi(parca_id, isteyen_usta_id, adet, aciklama)
        else:
            raise ValueError("Talep türü ödünç ya da satış olmalı.")
        if talep.adet > parca.adet:
            raise ValueError(f"Bu dükkânda sadece {parca.adet} adet {parca.ad} var.")
        talep.id = self.vt.talep_ekle(talep.parca_id, talep.isteyen_usta_id, talep.adet,
                                      talep.tur, talep.aciklama)
        return talep

    def gelen_talepler(self, usta_id):
        return [Talep.satirdan(satir) for satir in self.vt.gelen_talepler(usta_id)]

    def giden_talepler(self, usta_id):
        return [Talep.satirdan(satir) for satir in self.vt.giden_talepler(usta_id)]

    def talep_onayla(self, talep_id):
        talep = self._talep_bul(talep_id)
        parca = self._parca_bul(talep.parca_id)
        talep.onayla()
        parca.stoktan_dus(talep.adet)
        if talep.borc_olusturur_mu():
            tutar = talep.adet * parca.fiyat
            aciklama = f"{talep.adet} adet {parca.ad} (satış)"
            if tutar > 0:
                self.vt.satis_onayini_kaydet(talep.id, parca.id, parca.adet, parca.usta_id,
                                             talep.isteyen_usta_id, tutar, aciklama)
                return talep
        self.vt.talep_durumu_ve_stok_guncelle(talep.id, talep.durum, parca.id, parca.adet)
        return talep

    def talep_reddet(self, talep_id):
        talep = self._talep_bul(talep_id)
        talep.reddet()
        self.vt.talep_durumu_guncelle(talep.id, talep.durum)
        return talep

    def talep_iade_et(self, talep_id):
        talep = self._talep_bul(talep_id)
        parca = self._parca_bul(talep.parca_id)
        talep.iade_et()  # satış talebinde SatisTalebi hata fırlatır
        parca.stoga_ekle(talep.adet)
        self.vt.talep_durumu_ve_stok_guncelle(talep.id, talep.durum, parca.id, parca.adet)
        return talep

    def talep_sil(self, talep_id, usta_id):
        talep = self._talep_bul(talep_id)
        if talep.isteyen_usta_id != usta_id:
            raise ValueError("Sadece kendi gönderdiğin talebi silebilirsin.")
        if not talep.silinebilir_mi():
            raise ValueError("Onaylanmış bir talep silinemez. Ödünçse önce iade edilmeli.")
        self.vt.talep_sil(talep.id)

    # ---------- ilanlar ----------
    def ilan_listele(self):
        return [Ilan.satirdan(satir) for satir in self.vt.ilan_listele()]

    def ilan_ekle(self, usta_id, aranan, aciklama):
        ilan = Ilan(usta_id, aranan, aciklama)
        ilan.id = self.vt.ilan_ekle(ilan.usta_id, ilan.aranan, ilan.aciklama)
        return ilan

    def ilan_guncelle(self, ilan_id, usta_id, aranan, aciklama):
        ilan = self._ilan_bul(ilan_id)
        if not ilan.sahibi_mi(usta_id):
            raise ValueError("Sadece kendi ilanını düzenleyebilirsin.")
        ilan.aranan = aranan
        ilan.aciklama = aciklama or ""
        self.vt.ilan_guncelle(ilan.id, ilan.aranan, ilan.aciklama)
        return ilan

    def ilan_sil(self, ilan_id, usta_id):
        ilan = self._ilan_bul(ilan_id)
        if not ilan.sahibi_mi(usta_id):
            raise ValueError("Sadece kendi ilanını kaldırabilirsin.")
        self.vt.ilan_sil(ilan.id)

    # ---------- mesajlar ----------
    def mesaj_gonder(self, gonderen_usta_id, alici_usta_id, metin):
        self._usta_bul(alici_usta_id)
        mesaj = Mesaj(gonderen_usta_id, alici_usta_id, metin)
        mesaj.id = self.vt.mesaj_ekle(mesaj.gonderen_usta_id, mesaj.alici_usta_id, mesaj.metin)
        return mesaj

    def konusmalar(self, usta_id):
        """Ustanın mesajlaştığı dükkânlar, son mesajı en yeni olan önce."""
        ustalar = {}
        for usta in self.usta_listele():
            ustalar[usta.id] = usta
        konusmalar = {}
        sira = []
        for satir in self.vt.kullanici_mesajlari(usta_id):
            mesaj = Mesaj.satirdan(satir)
            diger_id = mesaj.karsi_taraf(usta_id)
            if diger_id not in konusmalar:
                konusmalar[diger_id] = Konusma(ustalar[diger_id])
                sira.append(diger_id)
            konusmalar[diger_id].mesaj_ekle(mesaj, usta_id)
        return [konusmalar[diger_id] for diger_id in sira]

    def konusma_mesajlari(self, usta_id, diger_usta_id):
        """İki dükkân arasındaki mesajlar (eskiden yeniye). Gelen mesajlar okundu sayılır."""
        self.vt.mesajlari_okundu_yap(usta_id, diger_usta_id)
        return [Mesaj.satirdan(satir) for satir in self.vt.konusma_getir(usta_id, diger_usta_id)]

    def okunmamis_mesaj_sayisi(self, usta_id):
        toplam = 0
        for konusma in self.konusmalar(usta_id):
            toplam += konusma.okunmamis
        return toplam

    def mesaj_sil(self, mesaj_id, usta_id):
        satir = self.vt.mesaj_getir(mesaj_id)
        if satir is None:
            raise ValueError("Mesaj bulunamadı.")
        if not Mesaj.satirdan(satir).benden_mi(usta_id):
            raise ValueError("Sadece kendi gönderdiğin mesajı silebilirsin.")
        self.vt.mesaj_sil(mesaj_id)

    # ---------- hesap takibi ----------
    def _hareket_bul(self, hareket_id, usta_id):
        satir = self.vt.hareket_getir(hareket_id)
        if satir is None:
            raise ValueError("Hesap kaydı bulunamadı.")
        hareket = HesapHareketi.satirdan(satir)
        if not hareket.ilgili_mi(usta_id):
            raise ValueError("Bu kayıt senin hesabına ait değil.")
        if hareket.otomatik_mi():
            raise ValueError("Satış onayından gelen borç kaydı elle değiştirilemez.")
        return hareket

    def cari_hesaplar(self, usta_id):
        """Ustanın hesap hareketi olan her dükkân için bir CariHesap nesnesi."""
        ustalar = {}
        for usta in self.usta_listele():
            ustalar[usta.id] = usta
        hesaplar = {}
        for satir in self.vt.usta_hareketleri(usta_id):
            hareket = HesapHareketi.satirdan(satir)
            diger_id = hareket.karsi_taraf(usta_id)
            if diger_id not in hesaplar:
                hesaplar[diger_id] = CariHesap(usta_id, ustalar[diger_id])
            hesaplar[diger_id].hareket_ekle(hareket)
        return sorted(hesaplar.values(), key=lambda hesap: hesap.dukkan_adi)

    def cari_hesap(self, usta_id, diger_usta_id):
        hesap = CariHesap(usta_id, self._usta_bul(diger_usta_id))
        for satir in self.vt.usta_hareketleri(usta_id):
            hareket = HesapHareketi.satirdan(satir)
            if hareket.karsi_taraf(usta_id) == diger_usta_id:
                hesap.hareket_ekle(hareket)
        return hesap

    def hesap_toplamlari(self, usta_id):
        """(toplam alacak, toplam borç) döndürür."""
        alacak = 0
        borc = 0
        for hesap in self.cari_hesaplar(usta_id):
            if hesap.bakiye > 0:
                alacak += hesap.bakiye
            else:
                borc += -hesap.bakiye
        return alacak, borc

    def hareket_ekle(self, usta_id, diger_usta_id, islem, tutar, aciklama):
        if islem not in HESAP_ISLEMLERI:
            raise ValueError("Geçersiz hesap işlemi.")
        sinif, ben_alacakliyim = HESAP_ISLEMLERI[islem]
        if ben_alacakliyim:
            hareket = sinif(usta_id, diger_usta_id, tutar, aciklama)
        else:
            hareket = sinif(diger_usta_id, usta_id, tutar, aciklama)
        if isinstance(hareket, OdemeKaydi):
            bakiye = self.cari_hesap(usta_id, diger_usta_id).bakiye
            kalan_borc = bakiye if ben_alacakliyim else -bakiye
            if hareket.tutar > kalan_borc:
                raise ValueError(f"Ödeme, kalan borçtan fazla olamaz. Kalan borç: {max(kalan_borc, 0):.2f} ₺")
        hareket.id = self.vt.hareket_ekle(hareket.alacakli_usta_id, hareket.borclu_usta_id,
                                          hareket.tur, hareket.tutar, hareket.aciklama)
        return hareket

    def hareket_guncelle(self, hareket_id, usta_id, tutar, aciklama):
        hareket = self._hareket_bul(hareket_id, usta_id)
        hareket.tutar = tutar
        hareket.aciklama = aciklama or ""
        self.vt.hareket_guncelle(hareket.id, hareket.tutar, hareket.aciklama)
        return hareket

    def hareket_sil(self, hareket_id, usta_id):
        hareket = self._hareket_bul(hareket_id, usta_id)
        self.vt.hareket_sil(hareket.id)
