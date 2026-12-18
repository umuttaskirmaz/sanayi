"""Tüm sayfaların ortak iskeleti: başlık, alt başlık, gövde."""
import tkinter as tk
from tkinter import ttk

from gui.tema import RENK


class Sayfa(tk.Frame):
    BASLIK = ""
    ALT_BASLIK = ""

    def __init__(self, ebeveyn, ana_ekran):
        super().__init__(ebeveyn, bg=RENK["zemin"])
        self.ana = ana_ekran
        self.servis = ana_ekran.servis

        ust = ttk.Frame(self)
        ust.pack(fill="x", padx=32, pady=(26, 14))
        sol = ttk.Frame(ust)
        sol.pack(side="left", fill="x", expand=True)
        ttk.Label(sol, text=self.baslik(), style="Baslik.TLabel").pack(anchor="w")
        ttk.Label(sol, text=self.ALT_BASLIK, style="AltBaslik.TLabel").pack(anchor="w")
        self.ust_sag = ttk.Frame(ust)
        self.ust_sag.pack(side="right")

        self.govde = tk.Frame(self, bg=RENK["zemin"])
        self.govde.pack(fill="both", expand=True, padx=32, pady=(0, 22))
        self.kur()
        self.yenile()

    @property
    def usta_id(self):
        return self.ana.usta_id

    def baslik(self):
        return self.BASLIK

    def kur(self):
        """Alt sınıf widget'larını burada oluşturur."""

    def yenile(self):
        """Alt sınıf verisini burada servisten çeker."""

    def bildir(self, mesaj):
        self.ana.bildir(mesaj)
        self.ana.rozet_guncelle()
