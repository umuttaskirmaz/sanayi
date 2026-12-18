"""Ayırtmalar: gelen (onayla / reddet / iade alındı) ve gönderilen (geri çek) ayırtma istekleri."""
from PyQt6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from gui.ortak import (DURUM_ETIKET, DURUM_RENK, TUR_ETIKET, Sayfa, Tablo, al, bilgi, dugme,
                       dugme_satiri, guvenli, onayla)

KOLONLAR = [("Tarih", 125, "sol"), ("Dükkân", 160, "sol"), ("Parça", 0, "sol"),
            ("Adet", 55, "orta"), ("Tür", 95, "sol"), ("Durum", 100, "sol"), ("Not", 190, "sol")]


class TaleplerSayfasi(Sayfa):
    BASLIK = "Ayırtmalar"
    ALT_BASLIK = "Dükkânına gelen ve senin gönderdiğin parça ayırtma istekleri"

    def kur(self):
        self.sekmeler = QTabWidget()
        self.gelen = Tablo(KOLONLAR)
        self.giden = Tablo(KOLONLAR)
        self.sekmeler.addTab(self._sekme(self.gelen, [
            dugme("✓  Onayla", "vurgu", self._onayla),
            dugme("✕  Reddet", "tehlike", self._reddet),
            dugme("↩  Ödünç parça iade alındı", None, self._iade)]), "Gelen istekler")
        self.sekmeler.addTab(self._sekme(self.giden, [
            dugme("İsteği geri çek / sil", "tehlike", self._sil)]), "Gönderdiğim istekler")
        self.govde.addWidget(self.sekmeler, 1)

    @staticmethod
    def _sekme(tablo, dugmeler):
        sayfa = QWidget()
        duzen = QVBoxLayout(sayfa)
        duzen.setContentsMargins(14, 14, 14, 14)
        duzen.addWidget(tablo)
        duzen.addLayout(dugme_satiri(*dugmeler))
        return sayfa

    @staticmethod
    def _satir(t, dukkan_alani):
        return (str(al(t, "tarih"))[:16], al(t, dukkan_alani),
                f"{al(t, 'parca_ad')} ({al(t, 'parca_kod')})", al(t, "adet"),
                TUR_ETIKET.get(al(t, "tur"), al(t, "tur")),
                DURUM_ETIKET.get(al(t, "durum"), al(t, "durum")), al(t, "aciklama"))

    def yenile(self):
        _, gelen = guvenli(self, self.servis.gelen_talepler, usta_id=self.usta_id)
        _, giden = guvenli(self, self.servis.giden_talepler, usta_id=self.usta_id)
        renk = lambda t: DURUM_RENK.get(al(t, "durum"))
        self.gelen.doldur(gelen, lambda t: self._satir(t, "isteyen_dukkan"), renk=renk,
                          bos_mesaj="Gelen ayırtma isteği yok.")
        self.giden.doldur(giden, lambda t: self._satir(t, "veren_dukkan"), renk=renk,
                          bos_mesaj="Henüz istek göndermedin. “Parça Ara / Ayırt” sayfasından başla.")
        bekleyen = sum(1 for t in (gelen or []) if al(t, "durum") == "BEKLIYOR")
        self.sekmeler.setTabText(0, f"Gelen istekler ({bekleyen} bekliyor)" if bekleyen
                                 else "Gelen istekler")

    def _islem(self, metot, mesaj):
        talep = self.gelen.secili()
        if talep is None:
            bilgi(self, "İstek seçilmedi", "Önce listeden bir istek seçin.")
            return
        basarili, _ = guvenli(self, metot, talep_id=al(talep, "id"))
        if basarili:
            self.yenile()
            self.bildir(mesaj)

    def _onayla(self):
        self._islem(self.servis.talep_onayla,
                    "Ayırtma onaylandı; stok düştü, satışsa tutar karşı tarafın hesabına yazıldı.")

    def _reddet(self):
        self._islem(self.servis.talep_reddet, "Ayırtma reddedildi.")

    def _iade(self):
        self._islem(self.servis.talep_iade_et, "Ödünç parça iade alındı, stoğa geri eklendi.")

    def _sil(self):
        talep = self.giden.secili()
        if talep is None:
            bilgi(self, "İstek seçilmedi", "Önce listeden bir istek seçin.")
            return
        if not onayla(self, "İsteği sil", "Seçili ayırtma isteği silinsin mi?"):
            return
        basarili, _ = guvenli(self, self.servis.talep_sil, talep_id=al(talep, "id"),
                              usta_id=self.usta_id)
        if basarili:
            self.yenile()
            self.bildir("İstek silindi.")
