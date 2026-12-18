"""1. ekran: dükkân seçimi / yeni dükkân kaydı."""
import tkinter as tk
from tkinter import ttk, messagebox

from gui.tema import RENK, FONT
from gui.yardimci import Tablo, al, guvenli, kart
from gui.formlar import form_ac, USTA_ALANLARI


class GirisEkrani(tk.Frame):
    def __init__(self, ebeveyn, uygulama):
        super().__init__(ebeveyn, bg=RENK["zemin"])
        self.uyg = uygulama
        self.servis = uygulama.servis
        self._sol_panel()
        self._sag_panel()
        self.yenile()

    def _sol_panel(self):
        sol = tk.Frame(self, bg=RENK["yan"], width=400)
        sol.pack(side="left", fill="y")
        sol.pack_propagate(False)
        ic = tk.Frame(sol, bg=RENK["yan"], padx=40)
        ic.place(relx=0, rely=0.5, anchor="w", relwidth=1)

        tk.Label(ic, text="⚙", bg=RENK["yan"], fg=RENK["vurgu"],
                 font=(FONT, 40)).pack(anchor="w")
        tk.Label(ic, text="SANAYİ ESNAF\nSİSTEMİ", justify="left", bg=RENK["yan"], fg="white",
                 font=(FONT, 26, "bold")).pack(anchor="w")
        tk.Label(ic, text="Sanayi sitesinin ortak deposu", bg=RENK["yan"], fg=RENK["yan_yazi"],
                 font=(FONT, 12)).pack(anchor="w", pady=(0, 28))
        maddeler = [
            ("Stoğunu tut", "Rafındaki her parçayı, kritik seviyesiyle birlikte."),
            ("Komşunda ara", "Sende olmayan parça yan dükkânda var mı, gör."),
            ("Ödünç al, sat", "Talep gönder; onay, red ve iade kayıt altında."),
            ("Panoya yaz", "Bulunamayan parçayı tüm sanayiye duyur."),
        ]
        for baslik, aciklama in maddeler:
            satir = tk.Frame(ic, bg=RENK["yan"])
            satir.pack(anchor="w", pady=6, fill="x")
            tk.Frame(satir, bg=RENK["vurgu"], width=3, height=34).pack(side="left", padx=(0, 12))
            metin = tk.Frame(satir, bg=RENK["yan"])
            metin.pack(side="left", fill="x")
            tk.Label(metin, text=baslik, bg=RENK["yan"], fg="white",
                     font=(FONT, 10, "bold")).pack(anchor="w")
            tk.Label(metin, text=aciklama, bg=RENK["yan"], fg=RENK["yan_yazi"],
                     font=(FONT, 9)).pack(anchor="w")

    def _sag_panel(self):
        sag = tk.Frame(self, bg=RENK["zemin"], padx=48, pady=40)
        sag.pack(side="left", fill="both", expand=True)
        ttk.Label(sag, text="Dükkânını seç", style="Baslik.TLabel").pack(anchor="w")
        ttk.Label(sag, text="Listeden dükkânını seçip giriş yap ya da sanayiye yeni dükkân ekle.",
                  style="AltBaslik.TLabel").pack(anchor="w", pady=(2, 18))

        _dis, ic = kart(sag, fill="both", expand=True)
        self.tablo = Tablo(ic, [
            ("dukkan", "Dükkân", 220, "w"),
            ("usta", "Usta", 170, "w"),
            ("uzmanlik", "Uzmanlık", 140, "w"),
            ("adres", "Konum", 130, "w"),
        ], yukseklik=12)
        self.tablo.pack(fill="both", expand=True, padx=14, pady=(14, 8))
        self.tablo.cift_tik(self._giris)

        alt = ttk.Frame(ic, style="Kart.TFrame")
        alt.pack(fill="x", padx=14, pady=(4, 14))
        ttk.Button(alt, text="Giriş yap  →", style="Vurgu.TButton", command=self._giris,
                   cursor="hand2").pack(side="right")
        ttk.Button(alt, text="+ Yeni dükkân kaydı", style="Ikincil.TButton",
                   command=self._yeni, cursor="hand2").pack(side="left")

    def yenile(self):
        basarili, ustalar = guvenli(self, self.servis.usta_listele)
        self.tablo.doldur(ustalar if basarili else [], lambda u: (
            al(u, "dukkan_adi"), al(u, "ad_soyad"), al(u, "uzmanlik"), al(u, "adres")),
            bos_mesaj="Henüz kayıtlı dükkân yok. “Yeni dükkân kaydı” ile başlayın.")

    def _giris(self):
        usta = self.tablo.secili()
        if usta is None:
            messagebox.showinfo("Dükkân seçilmedi", "Önce listeden bir dükkân seçin.", parent=self)
            return
        self.uyg.ana_goster(usta)

    def _yeni(self):
        veri = form_ac(self, "Yeni dükkân kaydı", USTA_ALANLARI, kaydet_metni="Kaydet")
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.usta_ekle, **veri)
        if basarili:
            self.yenile()
