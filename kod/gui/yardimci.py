"""Arayüzün ortak parçaları: kayıttan alan okuma, güvenli çağrı, tablo, kart."""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from gui.tema import RENK, FONT

TUR_ETIKET = {"ODUNC": "Ödünç", "SATIS": "Satın alma"}
DURUM_ETIKET = {
    "BEKLIYOR": "Bekliyor",
    "ONAYLANDI": "Onaylandı",
    "REDDEDILDI": "Reddedildi",
    "IADE_EDILDI": "İade edildi",
}


def al(kayit, alan, varsayilan=""):
    """Servisten gelen kayıt sözlük, sqlite3.Row ya da nesne olabilir; üçünü de okur."""
    if kayit is None:
        return varsayilan
    if isinstance(kayit, dict):
        deger = kayit.get(alan, varsayilan)
    else:
        try:
            deger = kayit[alan]
        except (KeyError, IndexError, TypeError):
            deger = getattr(kayit, alan, varsayilan)
    return varsayilan if deger is None else deger


def para(deger) -> str:
    try:
        metin = f"{float(deger):,.2f}"
    except (TypeError, ValueError):
        return "-"
    return metin.replace(",", "X").replace(".", ",").replace("X", ".") + " ₺"


def guvenli(pencere, islem, *args, **kwargs):
    """Servis metodunu çağırır; hata olursa anlamlı mesaj gösterir.
    Dönüş: (basarili_mi, sonuc)"""
    try:
        return True, islem(*args, **kwargs)
    except ValueError as hata:
        messagebox.showwarning("İşlem yapılamadı", str(hata), parent=pencere)
    except sqlite3.IntegrityError as hata:
        messagebox.showerror("Kayıt çakışması",
                             f"Veri tabanı bu kaydı kabul etmedi.\n\nAyrıntı: {hata}", parent=pencere)
    except sqlite3.Error as hata:
        messagebox.showerror("Veri tabanı hatası", f"Ayrıntı: {hata}", parent=pencere)
    except NotImplementedError:
        messagebox.showinfo("Henüz hazır değil",
                            "Bu işlemin servis metodu henüz yazılmamış.", parent=pencere)
    except Exception as hata:  # beklenmeyen her şey: uygulama çökmesin
        messagebox.showerror("Beklenmeyen hata", f"{type(hata).__name__}: {hata}", parent=pencere)
    return False, None


def onayla(pencere, baslik, mesaj) -> bool:
    return messagebox.askyesno(baslik, mesaj, parent=pencere, icon="warning")


class Tablo(ttk.Frame):
    """Treeview + kaydırma çubuğu. kolonlar: [(anahtar, başlık, genişlik, hizalama), ...]"""

    def __init__(self, ebeveyn, kolonlar, yukseklik=10):
        super().__init__(ebeveyn, style="Kart.TFrame")
        self._kayitlar = {}
        self._siralama = {}
        anahtarlar = [k[0] for k in kolonlar]
        self.agac = ttk.Treeview(self, columns=anahtarlar, show="headings",
                                 height=yukseklik, selectmode="browse")
        for anahtar, baslik, genislik, hiza in kolonlar:
            self.agac.heading(anahtar, text=baslik, anchor=hiza,
                              command=lambda a=anahtar: self._sirala(a))
            self.agac.column(anahtar, width=genislik, minwidth=50, anchor=hiza, stretch=True)
        kaydirma = ttk.Scrollbar(self, orient="vertical", command=self.agac.yview)
        self.agac.configure(yscrollcommand=kaydirma.set)
        self.agac.grid(row=0, column=0, sticky="nsew")
        kaydirma.grid(row=0, column=1, sticky="ns")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.agac.tag_configure("cift", background=RENK["cift_satir"])
        self.agac.tag_configure("kritik", foreground=RENK["kotu"])
        self.agac.tag_configure("BEKLIYOR", foreground=RENK["uyari"])
        self.agac.tag_configure("ONAYLANDI", foreground=RENK["iyi"])
        self.agac.tag_configure("REDDEDILDI", foreground=RENK["soluk"])
        self.agac.tag_configure("IADE_EDILDI", foreground=RENK["soluk"])
        self.agac.tag_configure("benim", foreground=RENK["vurgu_koyu"])

        self._bos = tk.Label(self, text="", bg=RENK["kart"], fg=RENK["soluk"], font=(FONT, 10))

    def doldur(self, kayitlar, degerler, etiket=None, bos_mesaj="Gösterilecek kayıt yok."):
        self.agac.delete(*self.agac.get_children())
        self._kayitlar.clear()
        for sira, kayit in enumerate(kayitlar or []):
            iid = str(al(kayit, "id", f"satir{sira}"))
            if iid in self._kayitlar:
                iid = f"{iid}_{sira}"
            etiketler = []
            if sira % 2:
                etiketler.append("cift")
            if etiket:
                ek = etiket(kayit)
                if ek:
                    etiketler.append(ek)
            self.agac.insert("", "end", iid=iid, values=degerler(kayit), tags=etiketler)
            self._kayitlar[iid] = kayit
        if self._kayitlar:
            self._bos.place_forget()
        else:
            self._bos.configure(text=bos_mesaj)
            self._bos.place(relx=0.5, rely=0.55, anchor="center")

    def secili(self):
        secim = self.agac.selection()
        return self._kayitlar.get(secim[0]) if secim else None

    def cift_tik(self, fonksiyon):
        self.agac.bind("<Double-1>", lambda _o: fonksiyon())

    def _sirala(self, kolon):
        ters = self._siralama.get(kolon, False)
        satirlar = [(self.agac.set(iid, kolon), iid) for iid in self.agac.get_children("")]

        def anahtar(ikili):
            metin = ikili[0].replace(" ₺", "").replace(".", "").replace(",", ".")
            try:
                return (0, float(metin))
            except ValueError:
                return (1, ikili[0].lower())

        satirlar.sort(key=anahtar, reverse=ters)
        for sira, (_d, iid) in enumerate(satirlar):
            self.agac.move(iid, "", sira)
            etiketler = [e for e in self.agac.item(iid, "tags") if e != "cift"]
            if sira % 2:
                etiketler.append("cift")
            self.agac.item(iid, tags=etiketler)
        self._siralama[kolon] = not ters


def kart(ebeveyn, **pack):
    """Beyaz, ince kenarlı kutu döndürür."""
    dis = tk.Frame(ebeveyn, bg=RENK["cizgi"])
    ic = tk.Frame(dis, bg=RENK["kart"])
    ic.pack(fill="both", expand=True, padx=1, pady=1)
    if pack:
        dis.pack(**pack)
    return dis, ic


def dugme_satiri(ebeveyn, dugmeler):
    """dugmeler: [(metin, komut, stil), ...] -> yatay düğme satırı"""
    satir = ttk.Frame(ebeveyn, style="Kart.TFrame")
    for metin, komut, stil in dugmeler:
        ttk.Button(satir, text=metin, command=komut, style=stil, cursor="hand2").pack(
            side="left", padx=(0, 8))
    return satir
