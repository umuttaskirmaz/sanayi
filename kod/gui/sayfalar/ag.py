"""Sanayi Ağı: diğer dükkânların stoğunda parça ara, talep gönder."""
import tkinter as tk
from tkinter import ttk, messagebox

from gui.tema import RENK, FONT
from gui.yardimci import Tablo, al, para, guvenli, kart, dugme_satiri
from gui.formlar import form_ac, TALEP_ALANLARI, KATEGORILER
from gui.sayfalar.temel import Sayfa

TUMU = "Tüm kategoriler"


class AgSayfasi(Sayfa):
    BASLIK = "Sanayi Ağı"
    ALT_BASLIK = "Sende olmayan parça komşu dükkânlarda var mı? Ara, ödünç iste ya da satın al."

    def kur(self):
        dis, ic = kart(self.govde, fill="both", expand=True)
        arac = tk.Frame(ic, bg=RENK["kart"])
        arac.pack(fill="x", padx=16, pady=(14, 10))
        self.metin = tk.StringVar()
        giris = ttk.Entry(arac, textvariable=self.metin, width=40, font=(FONT, 11))
        giris.pack(side="left")
        giris.bind("<Return>", lambda _o: self.yenile())
        self.kategori = ttk.Combobox(arac, values=[TUMU] + KATEGORILER, state="readonly", width=18)
        self.kategori.set(TUMU)
        self.kategori.pack(side="left", padx=8)
        self.kategori.bind("<<ComboboxSelected>>", lambda _o: self.yenile())
        ttk.Button(arac, text="Ara", style="Vurgu.TButton", command=self.yenile,
                   cursor="hand2").pack(side="left")
        self.ozet = tk.Label(arac, text="", bg=RENK["kart"], fg=RENK["soluk"], font=(FONT, 9))
        self.ozet.pack(side="right")

        self.tablo = Tablo(ic, [
            ("dukkan", "Dükkân", 160, "w"), ("parca", "Parça", 180, "w"),
            ("kod", "Kod", 90, "w"), ("arac", "Uyumlu araç", 150, "w"),
            ("adet", "Mevcut", 65, "center"), ("fiyat", "Fiyat", 90, "e"),
            ("telefon", "Telefon", 115, "w"),
        ], yukseklik=14)
        self.tablo.pack(fill="both", expand=True, padx=16)
        self.tablo.cift_tik(self._iste)

        dugme_satiri(ic, [("⇄  Parça iste", self._iste, "Vurgu.TButton"),
                          ("Bulamadım, panoya yaz", lambda: self.ana.goster("pano"),
                           "Ikincil.TButton")]
                     ).pack(anchor="w", padx=16, pady=14)

    def yenile(self):
        kategori = self.kategori.get()
        _, sonuclar = guvenli(self, self.servis.parca_ara, metin=self.metin.get().strip(),
                              kategori=None if kategori == TUMU else kategori,
                              haric_usta_id=self.usta_id)
        sonuclar = sonuclar or []
        self.tablo.doldur(sonuclar, lambda p: (
            al(p, "dukkan_adi"), al(p, "ad"), al(p, "kod"), al(p, "uyumlu_arac"),
            al(p, "adet"), para(al(p, "fiyat", 0)), al(p, "telefon")),
            bos_mesaj="Aradığın parça sanayide bulunamadı. Arananlar panosuna yazabilirsin.")
        self.ozet.configure(text=f"{len(sonuclar)} sonuç")

    def _iste(self):
        parca = self.tablo.secili()
        if parca is None:
            messagebox.showinfo("Parça seçilmedi", "Talep göndermek için listeden bir parça seçin.",
                                parent=self)
            return
        bilgi = (f"{al(parca, 'ad')} ({al(parca, 'kod')})\n"
                 f"{al(parca, 'dukkan_adi')} · mevcut {al(parca, 'adet')} adet · "
                 f"{para(al(parca, 'fiyat', 0))}")
        veri = form_ac(self, "Parça talebi", TALEP_ALANLARI, baslangic={"adet": 1, "tur": "ODUNC"},
                       bilgi=bilgi, kaydet_metni="Talebi gönder")
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.talep_olustur, isteyen_usta_id=self.usta_id,
                              parca_id=al(parca, "id"), **veri)
        if basarili:
            self.bildir(f"Talep {al(parca, 'dukkan_adi')} dükkânına gönderildi.")
