"""Arananlar Panosu: sanayide bulunamayan parçalar için ilan ver."""
from tkinter import ttk, messagebox

from gui.yardimci import Tablo, al, guvenli, onayla, kart, dugme_satiri
from gui.formlar import form_ac, ILAN_ALANLARI
from gui.sayfalar.temel import Sayfa


class PanoSayfasi(Sayfa):
    BASLIK = "Arananlar Panosu"
    ALT_BASLIK = "Kimsede bulunamayan parçalar · turuncu satırlar senin ilanların"

    def kur(self):
        ttk.Button(self.ust_sag, text="+ İlan ver", style="Vurgu.TButton",
                   command=self._ekle, cursor="hand2").pack(side="right")
        dis, ic = kart(self.govde, fill="both", expand=True)
        self.tablo = Tablo(ic, [
            ("tarih", "Tarih", 120, "w"), ("dukkan", "Dükkân", 170, "w"),
            ("aranan", "Aranan parça", 220, "w"), ("aciklama", "Açıklama", 320, "w"),
        ], yukseklik=15)
        self.tablo.pack(fill="both", expand=True, padx=16, pady=(14, 0))
        self.tablo.cift_tik(self._iletisim)
        dugme_satiri(ic, [("☎  Bende var, iletişim", self._iletisim, "Vurgu.TButton"),
                          ("Düzenle", self._duzenle, "Ikincil.TButton"),
                          ("Kaldır", self._sil, "Tehlike.TButton")]
                     ).pack(anchor="w", padx=16, pady=14)

    def yenile(self):
        _, ilanlar = guvenli(self, self.servis.ilan_listele)
        self.tablo.doldur(ilanlar, lambda i: (
            str(al(i, "tarih"))[:16], al(i, "dukkan_adi"), al(i, "aranan"), al(i, "aciklama")),
            etiket=lambda i: "benim" if al(i, "usta_id") == self.usta_id else None,
            bos_mesaj="Panoda ilan yok.")

    def _secili(self):
        ilan = self.tablo.secili()
        if ilan is None:
            messagebox.showinfo("İlan seçilmedi", "Önce listeden bir ilan seçin.", parent=self)
        return ilan

    def _ekle(self):
        veri = form_ac(self, "Arananlar panosuna ilan", ILAN_ALANLARI, kaydet_metni="Yayınla")
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.ilan_ekle, usta_id=self.usta_id, **veri)
        if basarili:
            self.yenile()
            self.bildir("İlan panoya asıldı.")

    def _duzenle(self):
        ilan = self._secili()
        if ilan is None:
            return
        veri = form_ac(self, "İlanı düzenle", ILAN_ALANLARI, baslangic=ilan)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.ilan_guncelle, ilan_id=al(ilan, "id"),
                              usta_id=self.usta_id, **veri)
        if basarili:
            self.yenile()
            self.bildir("İlan güncellendi.")

    def _sil(self):
        ilan = self._secili()
        if ilan is None:
            return
        if not onayla(self, "İlanı kaldır", f"“{al(ilan, 'aranan')}” ilanı panodan kaldırılsın mı?"):
            return
        basarili, _ = guvenli(self, self.servis.ilan_sil, ilan_id=al(ilan, "id"),
                              usta_id=self.usta_id)
        if basarili:
            self.yenile()
            self.bildir("İlan kaldırıldı.")

    def _iletisim(self):
        ilan = self._secili()
        if ilan is None:
            return
        messagebox.showinfo(
            "İletişim",
            f"{al(ilan, 'dukkan_adi')}\n“{al(ilan, 'aranan')}” arıyor.\n\n"
            f"Telefon: {al(ilan, 'telefon', '-') or '-'}",
            parent=self)
