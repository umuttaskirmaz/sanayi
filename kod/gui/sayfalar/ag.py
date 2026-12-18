"""Parça Ara / Ayırt: diğer dükkânların stoğunda parça ara, ödünç ya da satın alma için ayırt."""
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit

from gui.alanlar import AYIRTMA_ALANLARI, KATEGORILER
from gui.ortak import (Kart, Sayfa, Tablo, al, bilgi, dugme, dugme_satiri, etiket, form_ac,
                       guvenli, para)


class AgSayfasi(Sayfa):
    BASLIK = "Parça Ara / Ayırt"
    ALT_BASLIK = "Sende olmayan parça komşu dükkânlarda var mı? Bul, ayırt, yazış."

    def kur(self):
        kart = Kart()
        arac = QHBoxLayout()
        self.metin = QLineEdit()
        self.metin.setPlaceholderText("Parça adı, kodu ya da araç modeli…")
        self.metin.setFixedWidth(360)
        self.metin.returnPressed.connect(self.yenile)
        arac.addWidget(self.metin)
        self.kategori = QComboBox()
        self.kategori.addItem("Tüm kategoriler", None)
        for k in KATEGORILER:
            self.kategori.addItem(k, k)
        self.kategori.currentIndexChanged.connect(self.yenile)
        arac.addWidget(self.kategori)
        arac.addWidget(dugme("Ara", "vurgu", self.yenile))
        arac.addStretch()
        self.ozet = etiket("", "soluk")
        arac.addWidget(self.ozet)
        kart.icerik.addLayout(arac)

        self.tablo = Tablo([("Dükkân", 160, "sol"), ("Parça", 0, "sol"), ("Kod", 95, "sol"),
                            ("Uyumlu araç", 160, "sol"), ("Mevcut", 70, "orta"),
                            ("Fiyat", 100, "sag"), ("Telefon", 120, "sol")])
        self.tablo.cift_tiklaninca(self._ayirt)
        kart.icerik.addWidget(self.tablo)
        kart.icerik.addLayout(dugme_satiri(
            dugme("⇄  Parçayı ayırt", "vurgu", self._ayirt),
            dugme("✉  Dükkâna mesaj at", None, self._mesaj),
            dugme("Bulamadım, panoya yaz", None, lambda: self.ana.goster("pano"))))
        self.govde.addWidget(kart, 1)

    def yenile(self):
        _, sonuclar = guvenli(self, self.servis.parca_ara, metin=self.metin.text().strip(),
                              kategori=self.kategori.currentData(), haric_usta_id=self.usta_id)
        sonuclar = sonuclar or []
        self.tablo.doldur(sonuclar, lambda p: (
            al(p, "dukkan_adi"), al(p, "ad"), al(p, "kod"), al(p, "uyumlu_arac"), al(p, "adet"),
            (para(al(p, "fiyat", 0)), al(p, "fiyat", 0)), al(p, "telefon")),
            bos_mesaj="Aradığın parça sanayide bulunamadı. Arananlar panosuna yazabilirsin.")
        self.ozet.setText(f"{len(sonuclar)} sonuç")

    def _secili(self):
        parca = self.tablo.secili()
        if parca is None:
            bilgi(self, "Parça seçilmedi", "Önce listeden bir parça seçin.")
        return parca

    def _ayirt(self):
        parca = self._secili()
        if parca is None:
            return
        aciklama = (f"{al(parca, 'ad')} ({al(parca, 'kod')}) — {al(parca, 'dukkan_adi')}\n"
                    f"Mevcut {al(parca, 'adet')} adet · birim fiyat {para(al(parca, 'fiyat', 0))}")
        veri = form_ac(self, "Parça ayırt", AYIRTMA_ALANLARI, baslangic={"adet": 1, "tur": "ODUNC"},
                       aciklama=aciklama, kaydet_metni="Ayırtma isteği gönder")
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.talep_olustur, isteyen_usta_id=self.usta_id,
                              parca_id=al(parca, "id"), **veri)
        if basarili:
            self.bildir(f"Ayırtma isteği {al(parca, 'dukkan_adi')} dükkânına gönderildi.")

    def _mesaj(self):
        parca = self._secili()
        if parca is not None:
            self.ana.goster("mesajlar", diger_usta_id=al(parca, "usta_id"),
                            taslak=f"Merhaba, {al(parca, 'ad')} ({al(parca, 'kod')}) hakkında yazıyorum. ")
