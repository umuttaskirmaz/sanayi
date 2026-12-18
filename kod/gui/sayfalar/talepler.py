"""Talepler: gelen (onayla / reddet / iade alındı) ve giden (geri çek) talepler."""
from tkinter import ttk, messagebox

from gui.tema import RENK
from gui.yardimci import (Tablo, al, guvenli, onayla, kart, dugme_satiri,
                          TUR_ETIKET, DURUM_ETIKET)
from gui.sayfalar.temel import Sayfa


class TaleplerSayfasi(Sayfa):
    BASLIK = "Talepler"
    ALT_BASLIK = "Dükkânına gelen ve senin gönderdiğin parça talepleri"

    def kur(self):
        self.sekmeler = ttk.Notebook(self.govde)
        self.sekmeler.pack(fill="both", expand=True)

        _dis, gelen = kart(self.sekmeler)
        self.sekmeler.add(_dis, text="  Gelen talepler  ")
        self.gelen_tablo = Tablo(gelen, [
            ("tarih", "Tarih", 120, "w"), ("dukkan", "İsteyen dükkân", 160, "w"),
            ("parca", "Parça", 190, "w"), ("adet", "Adet", 55, "center"),
            ("tur", "Tür", 95, "w"), ("durum", "Durum", 100, "w"), ("not", "Not", 200, "w"),
        ], yukseklik=13)
        self.gelen_tablo.pack(fill="both", expand=True, padx=16, pady=(14, 0))
        dugme_satiri(gelen, [
            ("✓  Onayla", self._onayla, "Vurgu.TButton"),
            ("✕  Reddet", self._reddet, "Tehlike.TButton"),
            ("↩  İade alındı", self._iade, "Ikincil.TButton"),
        ]).pack(anchor="w", padx=16, pady=14)

        _dis2, giden = kart(self.sekmeler)
        self.sekmeler.add(_dis2, text="  Gönderdiğim talepler  ")
        self.giden_tablo = Tablo(giden, [
            ("tarih", "Tarih", 120, "w"), ("dukkan", "Veren dükkân", 160, "w"),
            ("parca", "Parça", 190, "w"), ("adet", "Adet", 55, "center"),
            ("tur", "Tür", 95, "w"), ("durum", "Durum", 100, "w"), ("not", "Not", 200, "w"),
        ], yukseklik=13)
        self.giden_tablo.pack(fill="both", expand=True, padx=16, pady=(14, 0))
        dugme_satiri(giden, [
            ("Talebi geri çek / sil", self._sil, "Tehlike.TButton"),
        ]).pack(anchor="w", padx=16, pady=14)

    @staticmethod
    def _satir(t, dukkan_alani):
        parca = f"{al(t, 'parca_ad')} ({al(t, 'parca_kod')})" if al(t, "parca_kod") else al(t, "parca_ad")
        return (str(al(t, "tarih"))[:16], al(t, dukkan_alani), parca, al(t, "adet"),
                TUR_ETIKET.get(al(t, "tur"), al(t, "tur")),
                DURUM_ETIKET.get(al(t, "durum"), al(t, "durum")), al(t, "aciklama"))

    def yenile(self):
        _, gelen = guvenli(self, self.servis.gelen_talepler, usta_id=self.usta_id)
        _, giden = guvenli(self, self.servis.giden_talepler, usta_id=self.usta_id)
        self.gelen_tablo.doldur(gelen, lambda t: self._satir(t, "isteyen_dukkan"),
                                etiket=lambda t: al(t, "durum"), bos_mesaj="Gelen talep yok.")
        self.giden_tablo.doldur(giden, lambda t: self._satir(t, "veren_dukkan"),
                                etiket=lambda t: al(t, "durum"),
                                bos_mesaj="Henüz talep göndermedin. Sanayi Ağı'ndan parça isteyebilirsin.")
        bekleyen = sum(1 for t in (gelen or []) if al(t, "durum") == "BEKLIYOR")
        self.sekmeler.tab(0, text=f"  Gelen talepler ({bekleyen} bekliyor)  " if bekleyen
                          else "  Gelen talepler  ")

    def _secili_gelen(self):
        talep = self.gelen_tablo.secili()
        if talep is None:
            messagebox.showinfo("Talep seçilmedi", "Önce listeden bir talep seçin.", parent=self)
        return talep

    def _islem(self, metot, mesaj):
        talep = self._secili_gelen()
        if talep is None:
            return
        basarili, _ = guvenli(self, metot, talep_id=al(talep, "id"))
        if basarili:
            self.yenile()
            self.bildir(mesaj)

    def _onayla(self):
        self._islem(self.servis.talep_onayla, "Talep onaylandı, stoğun güncellendi.")

    def _reddet(self):
        self._islem(self.servis.talep_reddet, "Talep reddedildi.")

    def _iade(self):
        self._islem(self.servis.talep_iade_et, "Ödünç parça iade alındı, stoğa geri eklendi.")

    def _sil(self):
        talep = self.giden_tablo.secili()
        if talep is None:
            messagebox.showinfo("Talep seçilmedi", "Önce listeden bir talep seçin.", parent=self)
            return
        if not onayla(self, "Talebi sil", "Seçili talep silinsin mi?"):
            return
        basarili, _ = guvenli(self, self.servis.talep_sil, talep_id=al(talep, "id"),
                              usta_id=self.usta_id)
        if basarili:
            self.yenile()
            self.bildir("Talep silindi.")
