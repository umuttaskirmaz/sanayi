"""Ayırtmalar: gelen (onayla / reddet / iade alındı) ve gönderilen (geri çek) ayırtma istekleri.
Bir isteğe çift tıklanınca ya da "Büyüt" ile notunun tamamı ve işlemleri tek pencerede açılır."""
from PyQt6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from gui.ortak import (DURUM_ETIKET, DURUM_RENK, TUR_ETIKET, Sayfa, Tablo, al, bilgi, detay_ac, dugme,
                       dugme_satiri, etiket, guvenli, onayla)
from gui.stil import RENK

KOLONLAR = [("Tarih", 125, "sol"), ("Dükkân", 160, "sol"), ("Parça", 0, "sol"),
            ("Adet", 55, "orta"), ("Tür", 95, "sol"), ("Durum", 115, "sol", "rozet"), ("Not", 230, "sol")]


def talep_detayi(sayfa, talep, gelen):
    """Bir ayırtma isteğini büyük pencerede gösterir. Panel sayfası da bunu kullanır."""
    durum = al(talep, "durum")
    dugmeler = []
    if gelen:
        if durum == "BEKLIYOR":
            dugmeler += [("Onayla", "vurgu", "onay", lambda: sayfa.talep_islemi(talep, "onay")),
                         ("Reddet", "tehlike", "red", lambda: sayfa.talep_islemi(talep, "red"))]
        if durum == "ONAYLANDI" and al(talep, "tur") == "ODUNC":
            dugmeler.append(("İade alındı", None, "iade", lambda: sayfa.talep_islemi(talep, "iade")))
        karsi_id, karsi_ad = al(talep, "isteyen_usta_id"), al(talep, "isteyen_dukkan")
    else:
        if durum != "ONAYLANDI":
            dugmeler.append(("İsteği geri çek", "tehlike", "cop", lambda: sayfa.talep_islemi(talep, "sil")))
        karsi_id, karsi_ad = al(talep, "veren_usta_id"), al(talep, "veren_dukkan")
    dugmeler.append((f"{karsi_ad} ile mesajlaş", None, "mesaj",
                     lambda: sayfa.ana.goster("mesajlar", diger_usta_id=karsi_id)))
    detay_ac(sayfa, f"{al(talep, 'parca_ad')}  ({al(talep, 'parca_kod')})",
             ust="Gelen ayırtma isteği" if gelen else "Gönderdiğin ayırtma isteği",
             rozet=(DURUM_ETIKET.get(durum, durum), DURUM_RENK.get(durum, RENK["soluk"])),
             alanlar=[("İsteyen dükkân", al(talep, "isteyen_dukkan")),
                      ("Parçanın sahibi", al(talep, "veren_dukkan")),
                      ("Tarih", str(al(talep, "tarih"))[:16]),
                      ("Adet", al(talep, "adet")),
                      ("Tür", TUR_ETIKET.get(al(talep, "tur"), al(talep, "tur"))),
                      ("Durum", DURUM_ETIKET.get(durum, durum))],
             uzun_baslik="İsteyenin notu", uzun_metin=al(talep, "aciklama"),
             dugmeler=dugmeler)


class TaleplerSayfasi(Sayfa):
    BASLIK = "Ayırtmalar"
    ALT_BASLIK = "Dükkânına gelen ve senin gönderdiğin parça ayırtma istekleri"

    def kur(self):
        self.sekmeler = QTabWidget()
        self.gelen = Tablo(KOLONLAR)
        self.giden = Tablo(KOLONLAR)
        self.gelen.cift_tiklaninca(lambda: self._buyut(self.gelen, True))
        self.giden.cift_tiklaninca(lambda: self._buyut(self.giden, False))
        self.sekmeler.addTab(self._sekme(self.gelen, [
            dugme("Büyüt", None, lambda: self._buyut(self.gelen, True), "buyut"),
            dugme("Onayla", "vurgu", self._onayla, "onay"),
            dugme("Reddet", "tehlike", self._reddet, "red"),
            dugme("Ödünç parça iade alındı", None, self._iade, "iade")]), "Gelen istekler")
        self.sekmeler.addTab(self._sekme(self.giden, [
            dugme("Büyüt", None, lambda: self._buyut(self.giden, False), "buyut"),
            dugme("İsteği geri çek / sil", "tehlike", self._sil, "cop")]), "Gönderdiğim istekler")
        self.govde.addWidget(self.sekmeler, 1)

    @staticmethod
    def _sekme(tablo, dugmeler):
        sayfa = QWidget()
        duzen = QVBoxLayout(sayfa)
        duzen.setContentsMargins(14, 14, 14, 14)
        duzen.addWidget(tablo)
        satir = dugme_satiri(*dugmeler)
        satir.addWidget(etiket("İpucu: isteğe çift tıklayınca notun tamamı açılır.", "ipucu"))
        duzen.addLayout(satir)
        return sayfa

    @staticmethod
    def _satir(t, dukkan_alani):
        return (str(al(t, "tarih"))[:16], al(t, dukkan_alani),
                f"{al(t, 'parca_ad')} ({al(t, 'parca_kod')})", al(t, "adet"),
                TUR_ETIKET.get(al(t, "tur"), al(t, "tur")),
                DURUM_ETIKET.get(al(t, "durum"), al(t, "durum")),
                " ".join(str(al(t, "aciklama")).split()))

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

    def _buyut(self, tablo, gelen):
        talep = tablo.secili()
        if talep is None:
            bilgi(self, "İstek seçilmedi", "Önce listeden bir istek seçin.")
            return
        talep_detayi(self, talep, gelen)

    def talep_islemi(self, talep, islem):
        """Detay penceresinden ve düğmelerden gelen işlemlerin tek giriş noktası."""
        if islem == "sil":
            if not onayla(self, "İsteği sil", "Seçili ayırtma isteği silinsin mi?"):
                return
            basarili, _ = guvenli(self, self.servis.talep_sil, talep_id=al(talep, "id"),
                                  usta_id=self.usta_id)
            mesaj = "İstek silindi."
        else:
            metot, mesaj = {
                "onay": (self.servis.talep_onayla,
                         "Ayırtma onaylandı; stok düştü, satışsa tutar karşı tarafın hesabına yazıldı."),
                "red": (self.servis.talep_reddet, "Ayırtma reddedildi."),
                "iade": (self.servis.talep_iade_et, "Ödünç parça iade alındı, stoğa geri eklendi."),
            }[islem]
            basarili, _ = guvenli(self, metot, talep_id=al(talep, "id"))
        if basarili:
            self.yenile()
            self.bildir(mesaj)

    def _gelen_islem(self, islem):
        talep = self.gelen.secili()
        if talep is None:
            bilgi(self, "İstek seçilmedi", "Önce listeden bir istek seçin.")
            return
        self.talep_islemi(talep, islem)

    def _onayla(self):
        self._gelen_islem("onay")

    def _reddet(self):
        self._gelen_islem("red")

    def _iade(self):
        self._gelen_islem("iade")

    def _sil(self):
        talep = self.giden.secili()
        if talep is None:
            bilgi(self, "İstek seçilmedi", "Önce listeden bir istek seçin.")
            return
        self.talep_islemi(talep, "sil")
