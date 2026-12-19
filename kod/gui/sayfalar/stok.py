"""Stoğum: aktif dükkânın parçaları için ekle / listele / güncelle / sil."""
from PyQt6.QtWidgets import QHBoxLayout, QLineEdit

from gui.alanlar import PARCA_ALANLARI
from gui.ortak import (Kart, Sayfa, Tablo, al, bilgi, dugme, dugme_satiri, etiket, form_ac,
                       guvenli, onayla, para)
from gui.stil import RENK


class StokSayfasi(Sayfa):
    BASLIK = "Stoğum"
    ALT_BASLIK = "Rafındaki parçalar · kırmızı satırlar kritik seviyede"

    def kur(self):
        self.ust_sag.addWidget(dugme("Parça ekle", "vurgu", self._ekle, "arti"))
        kart = Kart()
        arac = QHBoxLayout()
        self.arama = QLineEdit()
        self.arama.setPlaceholderText("Kod, ad, kategori veya araç ile süz")
        self.arama.setFixedWidth(340)
        self.arama.textChanged.connect(self._goster)
        arac.addWidget(self.arama)
        arac.addStretch()
        self.ozet = etiket("", "soluk")
        arac.addWidget(self.ozet)
        kart.icerik.addLayout(arac)
        self.tablo = Tablo([("Kod", 100, "sol"), ("Parça adı", 0, "sol"), ("Kategori", 110, "sol"),
                            ("Uyumlu araç", 170, "sol"), ("Adet", 60, "orta"),
                            ("Kritik", 60, "orta"), ("Birim fiyat", 110, "sag")])
        self.tablo.cift_tiklaninca(self._duzenle)
        kart.icerik.addWidget(self.tablo)
        kart.icerik.addLayout(dugme_satiri(dugme("Düzenle", None, self._duzenle, "kalem"),
                                           dugme("Sil", "tehlike", self._sil, "cop")))
        self.govde.addWidget(kart, 1)
        self._parcalar = []

    def yenile(self):
        _, parcalar = guvenli(self, self.servis.parca_listele, usta_id=self.usta_id)
        self._parcalar = parcalar or []
        self._goster()

    def _goster(self):
        aranan = self.arama.text().strip().lower()
        alanlar = ("kod", "ad", "kategori", "uyumlu_arac")
        gorunen = [p for p in self._parcalar
                   if not aranan or any(aranan in str(al(p, a)).lower() for a in alanlar)]
        self.tablo.doldur(gorunen, lambda p: (
            al(p, "kod"), al(p, "ad"), al(p, "kategori"), al(p, "uyumlu_arac"), al(p, "adet"),
            al(p, "min_stok"), (para(al(p, "fiyat", 0)), al(p, "fiyat", 0))),
            renk=lambda p: RENK["kotu"] if p.kritik_mi() else None,
            bos_mesaj="Eşleşen parça yok." if aranan else "Stoğun boş. “+ Parça ekle” ile başla.")
        self.ozet.setText(f"{len(gorunen)} / {len(self._parcalar)} parça")

    def _ekle(self):
        veri = form_ac(self, "Yeni parça", PARCA_ALANLARI, baslangic={"adet": 1, "min_stok": 2})
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.parca_ekle, usta_id=self.usta_id, **veri)
        if basarili:
            self.yenile()
            self.bildir(f"{veri['ad']} stoğa eklendi.")

    def _duzenle(self):
        parca = self.tablo.secili()
        if parca is None:
            bilgi(self, "Parça seçilmedi", "Düzenlemek için bir parça seçin.")
            return
        veri = form_ac(self, "Parçayı düzenle", PARCA_ALANLARI, baslangic=parca)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.parca_guncelle, parca_id=al(parca, "id"), **veri)
        if basarili:
            self.yenile()
            self.bildir(f"{veri['ad']} güncellendi.")

    def _sil(self):
        parca = self.tablo.secili()
        if parca is None:
            bilgi(self, "Parça seçilmedi", "Silmek için bir parça seçin.")
            return
        if not onayla(self, "Parçayı sil",
                      f"“{al(parca, 'ad')}” stoktan silinsin mi?\nBu parçaya ait ayırtmalar da silinir."):
            return
        basarili, _ = guvenli(self, self.servis.parca_sil, parca_id=al(parca, "id"))
        if basarili:
            self.yenile()
            self.bildir("Parça silindi.")
