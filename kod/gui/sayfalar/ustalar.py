"""Esnaf Rehberi: sanayideki dükkânlar için ekle / listele / güncelle / sil."""
from PyQt6.QtWidgets import QHBoxLayout, QLineEdit

from gui.alanlar import USTA_ALANLARI
from gui.ortak import (Kart, Sayfa, Tablo, al, bilgi, dugme, dugme_satiri, form_ac, guvenli,
                       onayla)
from gui.stil import RENK


class UstalarSayfasi(Sayfa):
    BASLIK = "Esnaf Rehberi"
    ALT_BASLIK = "Sanayideki tüm dükkânlar"

    def kur(self):
        self.ust_sag.addWidget(dugme("Dükkân ekle", "vurgu", self._ekle, "arti"))
        kart = Kart()
        arac = QHBoxLayout()
        self.arama = QLineEdit()
        self.arama.setPlaceholderText("Dükkân, usta ya da uzmanlık ara")
        self.arama.setFixedWidth(320)
        self.arama.textChanged.connect(self._goster)
        arac.addWidget(self.arama)
        arac.addStretch()
        kart.icerik.addLayout(arac)
        self.tablo = Tablo([("Dükkân", 200, "sol"), ("Usta", 170, "sol"), ("Uzmanlık", 140, "sol"),
                            ("Telefon", 140, "sol"), ("Konum", 0, "sol")])
        self.tablo.cift_tiklaninca(self._duzenle)
        kart.icerik.addWidget(self.tablo)
        kart.icerik.addLayout(dugme_satiri(
            dugme("Mesaj at", "vurgu", self._mesaj, "mesaj"),
            dugme("Hesabı gör", None, self._hesap, "hesap"),
            dugme("Düzenle", None, self._duzenle, "kalem"),
            dugme("Sil", "tehlike", self._sil, "cop")))
        self.govde.addWidget(kart, 1)
        self._ustalar = []

    def yenile(self):
        _, ustalar = guvenli(self, self.servis.usta_listele)
        self._ustalar = ustalar or []
        self._goster()

    def _goster(self):
        aranan = self.arama.text().strip().lower()
        gorunen = [u for u in self._ustalar if not aranan or any(
            aranan in str(al(u, a)).lower() for a in ("dukkan_adi", "ad_soyad", "uzmanlik"))]
        self.tablo.doldur(gorunen, lambda u: (
            al(u, "dukkan_adi"), al(u, "ad_soyad"), al(u, "uzmanlik"), al(u, "telefon"), al(u, "adres")),
            renk=lambda u: RENK["vurgu_koyu"] if al(u, "id") == self.usta_id else None)

    def _secili(self, islem):
        usta = self.tablo.secili()
        if usta is None:
            bilgi(self, "Dükkân seçilmedi", f"{islem} için bir dükkân seçin.")
        return usta

    def _baska_dukkan(self, islem):
        usta = self._secili(islem)
        if usta is not None and al(usta, "id") == self.usta_id:
            bilgi(self, "Senin dükkânın", "Bunun için başka bir dükkân seçmelisin.")
            return None
        return usta

    def _mesaj(self):
        usta = self._baska_dukkan("Mesaj atmak")
        if usta is not None:
            self.ana.goster("mesajlar", diger_usta_id=al(usta, "id"))

    def _hesap(self):
        usta = self._baska_dukkan("Hesabı görmek")
        if usta is not None:
            self.ana.goster("hesaplar", diger_usta_id=al(usta, "id"))

    def _ekle(self):
        veri = form_ac(self, "Yeni dükkân", USTA_ALANLARI)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.usta_ekle, **veri)
        if basarili:
            self.yenile()
            self.bildir(f"{veri['dukkan_adi']} eklendi.")

    def _duzenle(self):
        usta = self._secili("Düzenlemek")
        if usta is None:
            return
        veri = form_ac(self, "Dükkânı düzenle", USTA_ALANLARI, baslangic=usta)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.usta_guncelle, usta_id=al(usta, "id"), **veri)
        if basarili:
            if al(usta, "id") == self.usta_id:
                self.ana.usta_guncellendi()
            self.yenile()
            self.bildir(f"{veri['dukkan_adi']} güncellendi.")

    def _sil(self):
        usta = self._secili("Silmek")
        if usta is None:
            return
        kendisi = al(usta, "id") == self.usta_id
        uyari = "Bu SENİN dükkânın. Silersen giriş ekranına dönersin.\n\n" if kendisi else ""
        if not onayla(self, "Dükkânı sil", f"{uyari}“{al(usta, 'dukkan_adi')}” ve tüm parçaları, "
                                          f"ayırtmaları, mesajları, hesapları silinsin mi?"):
            return
        basarili, _ = guvenli(self, self.servis.usta_sil, usta_id=al(usta, "id"))
        if not basarili:
            return
        if kendisi:
            self.ana.dukkan_silindi()
            return
        self.yenile()
        self.bildir("Dükkân silindi.")
