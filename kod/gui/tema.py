"""Renkler, yazı tipleri ve ttk stilleri."""
import tkinter as tk
from tkinter import ttk

RENK = {
    "zemin": "#F3F0EA",
    "kart": "#FFFFFF",
    "yan": "#1F2A30",
    "yan_hover": "#2B3940",
    "yan_yazi": "#C9D1D4",
    "yazi": "#1F2A30",
    "soluk": "#6B7378",
    "vurgu": "#E8672A",
    "vurgu_koyu": "#C9531B",
    "cizgi": "#DDD7CC",
    "baslik_zemin": "#ECE7DD",
    "secili": "#FBE3D6",
    "iyi": "#2E7D4F",
    "uyari": "#B7791F",
    "kotu": "#B4372B",
    "cift_satir": "#FAF8F4",
}

FONT = "Segoe UI"


def stil_kur(kok: tk.Tk) -> None:
    kok.configure(bg=RENK["zemin"])
    s = ttk.Style(kok)
    s.theme_use("clam")

    s.configure(".", font=(FONT, 10), background=RENK["zemin"], foreground=RENK["yazi"])
    s.configure("TFrame", background=RENK["zemin"])
    s.configure("Kart.TFrame", background=RENK["kart"])
    s.configure("TLabel", background=RENK["zemin"], foreground=RENK["yazi"])
    s.configure("Kart.TLabel", background=RENK["kart"])
    s.configure("Baslik.TLabel", font=(FONT, 19, "bold"))
    s.configure("AltBaslik.TLabel", font=(FONT, 10), foreground=RENK["soluk"])
    s.configure("Bolum.TLabel", font=(FONT, 11, "bold"), background=RENK["kart"])
    s.configure("Hata.TLabel", foreground=RENK["kotu"], background=RENK["kart"])

    # Tablo
    s.configure("Treeview", background=RENK["kart"], fieldbackground=RENK["kart"],
                foreground=RENK["yazi"], rowheight=30, borderwidth=0, font=(FONT, 10))
    s.configure("Treeview.Heading", background=RENK["baslik_zemin"], foreground=RENK["yazi"],
                font=(FONT, 9, "bold"), relief="flat", padding=(8, 6))
    s.map("Treeview.Heading", background=[("active", RENK["cizgi"])])
    s.map("Treeview", background=[("selected", RENK["secili"])],
          foreground=[("selected", RENK["yazi"])])

    # Giriş alanları
    for ad in ("TEntry", "TCombobox", "TSpinbox"):
        s.configure(ad, padding=6, fieldbackground="white", bordercolor=RENK["cizgi"],
                    lightcolor=RENK["cizgi"], darkcolor=RENK["cizgi"], arrowsize=14)
        s.map(ad, bordercolor=[("focus", RENK["vurgu"])], lightcolor=[("focus", RENK["vurgu"])])
    s.map("TCombobox", fieldbackground=[("readonly", "white")])

    # Düğmeler
    s.configure("Vurgu.TButton", background=RENK["vurgu"], foreground="white",
                font=(FONT, 10, "bold"), padding=(16, 8), borderwidth=0, focusthickness=0)
    s.map("Vurgu.TButton", background=[("active", RENK["vurgu_koyu"]), ("disabled", "#E9B89F")])
    s.configure("Ikincil.TButton", background=RENK["baslik_zemin"], foreground=RENK["yazi"],
                padding=(14, 8), borderwidth=0, focusthickness=0)
    s.map("Ikincil.TButton", background=[("active", RENK["cizgi"])])
    s.configure("Tehlike.TButton", background="#F6DCD8", foreground=RENK["kotu"],
                padding=(14, 8), borderwidth=0, focusthickness=0)
    s.map("Tehlike.TButton", background=[("active", "#EFC6BF")])

    # Sekmeler
    s.configure("TNotebook", background=RENK["zemin"], borderwidth=0, tabmargins=(0, 0, 0, 0))
    s.configure("TNotebook.Tab", padding=(18, 8), font=(FONT, 10), background=RENK["baslik_zemin"],
                borderwidth=0)
    s.map("TNotebook.Tab", background=[("selected", RENK["kart"])],
          foreground=[("selected", RENK["vurgu_koyu"])])

    s.configure("Vertical.TScrollbar", background=RENK["baslik_zemin"], troughcolor=RENK["kart"],
                borderwidth=0, arrowsize=12)
