"""2. ekran: sol menü + seçilen sayfa + alt durum çubuğu."""
import tkinter as tk

from gui.tema import RENK, FONT
from gui.yardimci import al
from gui.sayfalar import (PanelSayfasi, StokSayfasi, AgSayfasi, TaleplerSayfasi,
                          PanoSayfasi, UstalarSayfasi)

MENU = [
    ("panel", "◧   Panel", PanelSayfasi),
    ("stok", "▤   Stoğum", StokSayfasi),
    ("ag", "⌕   Sanayi Ağı", AgSayfasi),
    ("talepler", "⇄   Talepler", TaleplerSayfasi),
    ("pano", "✎   Arananlar Panosu", PanoSayfasi),
    ("ustalar", "☰   Ustalar", UstalarSayfasi),
]


class AnaEkran(tk.Frame):
    def __init__(self, ebeveyn, uygulama):
        super().__init__(ebeveyn, bg=RENK["zemin"])
        self.uyg = uygulama
        self.servis = uygulama.servis
        self._menu_dugmeleri = {}
        self._rozet = None
        self._sayfa = None
        self._aktif = None

        self._yan_menu()
        sag = tk.Frame(self, bg=RENK["zemin"])
        sag.pack(side="left", fill="both", expand=True)
        self.icerik = tk.Frame(sag, bg=RENK["zemin"])
        self.icerik.pack(fill="both", expand=True)
        self.durum = tk.Label(sag, text="Hazır.", anchor="w", bg=RENK["baslik_zemin"],
                              fg=RENK["soluk"], font=(FONT, 9), padx=16, pady=5)
        self.durum.pack(fill="x", side="bottom")
        self.goster("panel")

    @property
    def usta(self):
        return self.uyg.aktif_usta

    @property
    def usta_id(self):
        return al(self.usta, "id", None)

    def _yan_menu(self):
        yan = tk.Frame(self, bg=RENK["yan"], width=236)
        yan.pack(side="left", fill="y")
        yan.pack_propagate(False)

        tk.Label(yan, text="⚙  SANAYİ ESNAF", bg=RENK["yan"], fg="white",
                 font=(FONT, 14, "bold"), anchor="w", padx=22).pack(fill="x", pady=(24, 18))

        kimlik = tk.Frame(yan, bg=RENK["yan_hover"], padx=16, pady=12)
        kimlik.pack(fill="x", padx=14, pady=(0, 18))
        tk.Label(kimlik, text=al(self.usta, "dukkan_adi"), bg=RENK["yan_hover"], fg="white",
                 font=(FONT, 11, "bold"), anchor="w", wraplength=180, justify="left").pack(fill="x")
        tk.Label(kimlik, text=f"{al(self.usta, 'ad_soyad')} · {al(self.usta, 'uzmanlik')}",
                 bg=RENK["yan_hover"], fg=RENK["yan_yazi"], font=(FONT, 9), anchor="w",
                 wraplength=180, justify="left").pack(fill="x")

        for anahtar, metin, _sinif in MENU:
            dugme = tk.Label(yan, text=metin, bg=RENK["yan"], fg=RENK["yan_yazi"],
                             font=(FONT, 11), anchor="w", padx=24, pady=10, cursor="hand2")
            dugme.pack(fill="x")
            dugme.bind("<Button-1>", lambda _o, a=anahtar: self.goster(a))
            dugme.bind("<Enter>", lambda _o, a=anahtar: self._uzerinde(a, True))
            dugme.bind("<Leave>", lambda _o, a=anahtar: self._uzerinde(a, False))
            self._menu_dugmeleri[anahtar] = dugme
            if anahtar == "talepler":
                self._rozet = tk.Label(dugme, text="", bg=RENK["vurgu"], fg="white",
                                       font=(FONT, 8, "bold"), padx=6)

        cikis = tk.Label(yan, text="⏻   Dükkân değiştir", bg=RENK["yan"], fg=RENK["yan_yazi"],
                         font=(FONT, 10), anchor="w", padx=24, pady=10, cursor="hand2")
        cikis.pack(side="bottom", fill="x", pady=(0, 16))
        cikis.bind("<Button-1>", lambda _o: self.uyg.giris_goster())

    def _uzerinde(self, anahtar, ustunde):
        if anahtar == self._aktif:
            return
        renk = RENK["yan_hover"] if ustunde else RENK["yan"]
        self._menu_dugmeleri[anahtar].configure(bg=renk)

    def goster(self, anahtar):
        self._aktif = anahtar
        for ad, dugme in self._menu_dugmeleri.items():
            if ad == anahtar:
                dugme.configure(bg=RENK["vurgu"], fg="white", font=(FONT, 11, "bold"))
            else:
                dugme.configure(bg=RENK["yan"], fg=RENK["yan_yazi"], font=(FONT, 11))
        if self._sayfa is not None:
            self._sayfa.destroy()
        sinif = next(s for a, _m, s in MENU if a == anahtar)
        self._sayfa = sinif(self.icerik, self)
        self._sayfa.pack(fill="both", expand=True)
        self.rozet_guncelle()

    def rozet_guncelle(self):
        """Talepler menüsünün yanında onay bekleyen gelen talep sayısını gösterir."""
        if self._rozet is None:
            return
        try:
            gelen = self.servis.gelen_talepler(usta_id=self.usta_id) or []
            sayi = sum(1 for t in gelen if al(t, "durum") == "BEKLIYOR")
        except Exception:
            sayi = 0
        if sayi:
            self._rozet.configure(text=str(sayi),
                                  bg=RENK["vurgu"] if self._aktif != "talepler" else "white",
                                  fg="white" if self._aktif != "talepler" else RENK["vurgu"])
            self._rozet.place(relx=1.0, x=-22, rely=0.5, anchor="e")
        else:
            self._rozet.place_forget()

    def bildir(self, mesaj):
        self.durum.configure(text="✓  " + mesaj, fg=RENK["iyi"])
        self.after(5000, lambda: self.durum.winfo_exists() and
                   self.durum.configure(text="Hazır.", fg=RENK["soluk"]))

    def usta_bilgisini_tazele(self):
        """Aktif usta düzenlenince menüdeki ad/uzmanlık bilgisi için ekranı baştan kurar."""
        for usta in self.servis.usta_listele() or []:
            if al(usta, "id") == self.usta_id:
                self.uyg.ana_goster(usta)
                return
