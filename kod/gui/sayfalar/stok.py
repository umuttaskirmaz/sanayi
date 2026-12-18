"""Stoğum: aktif dükkânın parçaları için ekle / listele / güncelle / sil."""
import tkinter as tk
from tkinter import ttk, messagebox

from gui.tema import RENK, FONT
from gui.yardimci import Tablo, al, para, guvenli, onayla, kart, dugme_satiri
from gui.formlar import form_ac, PARCA_ALANLARI
from gui.sayfalar.temel import Sayfa


class StokSayfasi(Sayfa):
    BASLIK = "Stoğum"
    ALT_BASLIK = "Rafındaki parçalar · kırmızı satırlar kritik seviyede"

    def kur(self):
        ttk.Button(self.ust_sag, text="+ Parça ekle", style="Vurgu.TButton",
                   command=self._ekle, cursor="hand2").pack(side="right")

        dis, ic = kart(self.govde, fill="both", expand=True)
        arac = tk.Frame(ic, bg=RENK["kart"])
        arac.pack(fill="x", padx=16, pady=(14, 10))
        tk.Label(arac, text="⌕", bg=RENK["kart"], fg=RENK["soluk"],
                 font=(FONT, 13)).pack(side="left", padx=(0, 6))
        self.arama = tk.StringVar()
        self.arama.trace_add("write", lambda *_a: self._goster())
        ttk.Entry(arac, textvariable=self.arama, width=36).pack(side="left")
        tk.Label(arac, text="kod, ad, kategori veya araç ile süz", bg=RENK["kart"],
                 fg=RENK["soluk"], font=(FONT, 9)).pack(side="left", padx=10)
        self.ozet = tk.Label(arac, text="", bg=RENK["kart"], fg=RENK["soluk"], font=(FONT, 9))
        self.ozet.pack(side="right")

        self.tablo = Tablo(ic, [
            ("kod", "Kod", 100, "w"), ("ad", "Parça adı", 200, "w"),
            ("kategori", "Kategori", 110, "w"), ("arac", "Uyumlu araç", 170, "w"),
            ("adet", "Adet", 60, "center"), ("min", "Kritik", 60, "center"),
            ("fiyat", "Birim fiyat", 100, "e"),
        ], yukseklik=14)
        self.tablo.pack(fill="both", expand=True, padx=16)
        self.tablo.cift_tik(self._duzenle)

        dugme_satiri(ic, [("Düzenle", self._duzenle, "Ikincil.TButton"),
                          ("Sil", self._sil, "Tehlike.TButton"),
                          ("Yenile", self.yenile, "Ikincil.TButton")]
                     ).pack(anchor="w", padx=16, pady=14)
        self._parcalar = []
        self._kritik_idler = set()

    def yenile(self):
        _, parcalar = guvenli(self, self.servis.parca_listele, usta_id=self.usta_id)
        _, kritikler = guvenli(self, self.servis.kritik_parcalar, usta_id=self.usta_id)
        self._parcalar = parcalar or []
        self._kritik_idler = {al(p, "id") for p in (kritikler or [])}
        self._goster()

    def _goster(self):
        aranan = self.arama.get().strip().lower()
        alanlar = ("kod", "ad", "kategori", "uyumlu_arac")
        gorunen = [p for p in self._parcalar
                   if not aranan or any(aranan in str(al(p, a)).lower() for a in alanlar)]
        self.tablo.doldur(gorunen, lambda p: (
            al(p, "kod"), al(p, "ad"), al(p, "kategori"), al(p, "uyumlu_arac"),
            al(p, "adet"), al(p, "min_stok"), para(al(p, "fiyat", 0))),
            etiket=lambda p: "kritik" if al(p, "id") in self._kritik_idler else None,
            bos_mesaj="Eşleşen parça yok." if aranan else "Stoğun boş. “+ Parça ekle” ile başla.")
        self.ozet.configure(text=f"{len(gorunen)} / {len(self._parcalar)} parça")

    def _ekle(self):
        veri = form_ac(self, "Yeni parça", PARCA_ALANLARI,
                       baslangic={"min_stok": 2, "adet": 1})
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.parca_ekle, usta_id=self.usta_id, **veri)
        if basarili:
            self.yenile()
            self.bildir(f"{veri['ad']} stoğa eklendi.")

    def _duzenle(self):
        parca = self.tablo.secili()
        if parca is None:
            messagebox.showinfo("Parça seçilmedi", "Düzenlemek için bir parça seçin.", parent=self)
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
            messagebox.showinfo("Parça seçilmedi", "Silmek için bir parça seçin.", parent=self)
            return
        if not onayla(self, "Parçayı sil",
                      f"“{al(parca, 'ad')}” stoktan silinsin mi?\nBu parçaya ait talepler de silinir."):
            return
        basarili, _ = guvenli(self, self.servis.parca_sil, parca_id=al(parca, "id"))
        if basarili:
            self.yenile()
            self.bildir("Parça silindi.")
