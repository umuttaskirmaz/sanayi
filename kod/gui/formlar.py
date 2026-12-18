"""Ekle/düzenle pencereleri (Toplevel). Form yalnızca girişin biçimini denetler
(boş mu, sayı mı); iş kurallarını servis katmanı denetler."""
import tkinter as tk
from tkinter import ttk

from gui.tema import RENK, FONT
from gui.yardimci import al

UZMANLIKLAR = ["Motor", "Oto Elektrik", "Kaporta-Boya", "Fren-Balata", "Lastik-Jant",
               "Şanzıman", "Klima", "Egzoz", "Genel Mekanik"]
KATEGORILER = ["Motor", "Elektrik", "Fren", "Süspansiyon", "Kaporta", "Şanzıman",
               "Soğutma", "Egzoz", "Filtre-Yağ", "Lastik-Jant", "Diğer"]

USTA_ALANLARI = [
    {"anahtar": "dukkan_adi", "etiket": "Dükkân adı"},
    {"anahtar": "ad_soyad", "etiket": "Usta adı soyadı"},
    {"anahtar": "uzmanlik", "etiket": "Uzmanlık", "tur": "secim", "secenekler": UZMANLIKLAR},
    {"anahtar": "telefon", "etiket": "Telefon", "ipucu": "05xx xxx xx xx"},
    {"anahtar": "adres", "etiket": "Blok / dükkân no", "zorunlu": False, "ipucu": "örn. C Blok No:14"},
]

PARCA_ALANLARI = [
    {"anahtar": "kod", "etiket": "Parça kodu", "ipucu": "örn. BSH-0986"},
    {"anahtar": "ad", "etiket": "Parça adı"},
    {"anahtar": "kategori", "etiket": "Kategori", "tur": "secim", "secenekler": KATEGORILER},
    {"anahtar": "uyumlu_arac", "etiket": "Uyumlu araç", "zorunlu": False,
     "ipucu": "örn. Fiat Doblo 1.3 Mjet"},
    {"anahtar": "adet", "etiket": "Adet", "tur": "tamsayi"},
    {"anahtar": "min_stok", "etiket": "Kritik stok seviyesi", "tur": "tamsayi",
     "ipucu": "Bu adede düşünce uyarı verilir"},
    {"anahtar": "fiyat", "etiket": "Birim fiyat (₺)", "tur": "ondalik"},
]

TALEP_ALANLARI = [
    {"anahtar": "adet", "etiket": "İstenen adet", "tur": "tamsayi"},
    {"anahtar": "tur", "etiket": "Talep türü", "tur": "secim",
     "secenekler": [("ODUNC", "Ödünç (iade edilecek)"), ("SATIS", "Satın alma")]},
    {"anahtar": "aciklama", "etiket": "Not", "tur": "uzun", "zorunlu": False,
     "ipucu": "örn. Akşama kadar lazım, müşteri bekliyor"},
]

ILAN_ALANLARI = [
    {"anahtar": "aranan", "etiket": "Aranan parça"},
    {"anahtar": "aciklama", "etiket": "Açıklama", "tur": "uzun", "zorunlu": False,
     "ipucu": "Araç, model yılı, aciliyet..."},
]


class FormPenceresi(tk.Toplevel):
    """Alan listesinden form üretir. Kaydet'e basılınca self.sonuc sözlüğü dolar."""

    def __init__(self, ebeveyn, baslik, alanlar, baslangic=None, bilgi=None, kaydet_metni="Kaydet"):
        super().__init__(ebeveyn)
        self.title(baslik)
        self.configure(bg=RENK["kart"])
        self.resizable(False, False)
        self.transient(ebeveyn.winfo_toplevel())
        self.alanlar = alanlar
        self.sonuc = None
        self._girdiler = {}

        govde = tk.Frame(self, bg=RENK["kart"], padx=26, pady=22)
        govde.pack(fill="both", expand=True)
        tk.Label(govde, text=baslik, bg=RENK["kart"], fg=RENK["yazi"],
                 font=(FONT, 15, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        satir = 1
        if bilgi:
            tk.Label(govde, text=bilgi, bg=RENK["kart"], fg=RENK["soluk"], font=(FONT, 10),
                     justify="left", wraplength=380).grid(row=satir, column=0, columnspan=2,
                                                         sticky="w", pady=(4, 0))
            satir += 1
        tk.Frame(govde, bg=RENK["vurgu"], height=3, width=48).grid(
            row=satir, column=0, sticky="w", pady=(10, 14))
        satir += 1

        for alan in alanlar:
            etiket = alan["etiket"] + ("" if alan.get("zorunlu", True) else "  (isteğe bağlı)")
            tk.Label(govde, text=etiket, bg=RENK["kart"], fg=RENK["soluk"],
                     font=(FONT, 9)).grid(row=satir, column=0, columnspan=2, sticky="w")
            satir += 1
            girdi = self._girdi_olustur(govde, alan)
            girdi.grid(row=satir, column=0, columnspan=2, sticky="ew", pady=(2, 0))
            satir += 1
            if alan.get("ipucu"):
                tk.Label(govde, text=alan["ipucu"], bg=RENK["kart"], fg="#A0A6A9",
                         font=(FONT, 8)).grid(row=satir, column=0, columnspan=2, sticky="w")
                satir += 1
            tk.Frame(govde, bg=RENK["kart"], height=8).grid(row=satir, column=0)
            satir += 1
            if baslangic is not None:
                self._deger_yaz(alan, al(baslangic, alan["anahtar"], ""))

        self._hata = ttk.Label(govde, text="", style="Hata.TLabel", wraplength=380)
        self._hata.grid(row=satir, column=0, columnspan=2, sticky="w")
        satir += 1

        alt = ttk.Frame(govde, style="Kart.TFrame")
        alt.grid(row=satir, column=0, columnspan=2, sticky="e", pady=(10, 0))
        ttk.Button(alt, text="Vazgeç", style="Ikincil.TButton", command=self.destroy,
                   cursor="hand2").pack(side="left", padx=(0, 8))
        ttk.Button(alt, text=kaydet_metni, style="Vurgu.TButton", command=self._kaydet,
                   cursor="hand2").pack(side="left")
        govde.columnconfigure(0, weight=1, minsize=380)

        self.bind("<Return>", lambda _o: self._kaydet())
        self.bind("<Escape>", lambda _o: self.destroy())
        self._ortala(ebeveyn)
        self.grab_set()
        ilk = next(iter(self._girdiler.values()), None)
        if ilk is not None:
            ilk.focus_set()

    # --- iç yardımcılar -------------------------------------------------------
    def _girdi_olustur(self, ebeveyn, alan):
        tur = alan.get("tur", "metin")
        if tur == "secim":
            secenekler = alan["secenekler"]
            etiketler = [s[1] if isinstance(s, tuple) else s for s in secenekler]
            girdi = ttk.Combobox(ebeveyn, values=etiketler, state="readonly", font=(FONT, 10))
            if etiketler:
                girdi.current(0)
        elif tur == "uzun":
            girdi = tk.Text(ebeveyn, height=3, font=(FONT, 10), relief="flat", wrap="word",
                            highlightthickness=1, highlightbackground=RENK["cizgi"],
                            highlightcolor=RENK["vurgu"], padx=6, pady=4)
        else:
            girdi = ttk.Entry(ebeveyn, font=(FONT, 10))
        self._girdiler[alan["anahtar"]] = girdi
        return girdi

    def _ham_deger(self, alan):
        girdi = self._girdiler[alan["anahtar"]]
        if isinstance(girdi, tk.Text):
            return girdi.get("1.0", "end").strip()
        metin = girdi.get().strip()
        if alan.get("tur") == "secim":
            for secenek in alan["secenekler"]:
                if isinstance(secenek, tuple) and secenek[1] == metin:
                    return secenek[0]
        return metin

    def _deger_yaz(self, alan, deger):
        girdi = self._girdiler[alan["anahtar"]]
        deger = "" if deger is None else deger
        if isinstance(girdi, tk.Text):
            girdi.delete("1.0", "end")
            girdi.insert("1.0", str(deger))
        elif alan.get("tur") == "secim":
            for secenek in alan["secenekler"]:
                kod, etiket = secenek if isinstance(secenek, tuple) else (secenek, secenek)
                if kod == deger:
                    girdi.set(etiket)
        else:
            girdi.delete(0, "end")
            if alan.get("tur") == "ondalik" and deger != "":
                deger = str(deger).replace(".", ",")
            girdi.insert(0, str(deger))

    def _hata_goster(self, alan, mesaj):
        self._hata.configure(text="⚠  " + mesaj)
        self._girdiler[alan["anahtar"]].focus_set()

    def _kaydet(self):
        veri = {}
        for alan in self.alanlar:
            ham = self._ham_deger(alan)
            if not ham:
                if alan.get("zorunlu", True):
                    self._hata_goster(alan, f"“{alan['etiket']}” alanı boş bırakılamaz.")
                    return
                veri[alan["anahtar"]] = ""
                continue
            tur = alan.get("tur", "metin")
            try:
                if tur == "tamsayi":
                    ham = int(ham)
                elif tur == "ondalik":
                    ham = float(ham.replace(".", "").replace(",", ".") if "," in ham else ham)
            except ValueError:
                beklenen = "tam sayı (örn. 5)" if tur == "tamsayi" else "sayı (örn. 249,90)"
                self._hata_goster(alan, f"“{alan['etiket']}” bir {beklenen} olmalı.")
                return
            veri[alan["anahtar"]] = ham
        self.sonuc = veri
        self.destroy()

    def _ortala(self, ebeveyn):
        self.update_idletasks()
        ust = ebeveyn.winfo_toplevel()
        x = ust.winfo_rootx() + (ust.winfo_width() - self.winfo_width()) // 2
        y = ust.winfo_rooty() + (ust.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def form_ac(ebeveyn, baslik, alanlar, baslangic=None, bilgi=None, kaydet_metni="Kaydet"):
    """Formu açar, kapanana kadar bekler; iptal edilirse None döner."""
    pencere = FormPenceresi(ebeveyn, baslik, alanlar, baslangic, bilgi, kaydet_metni)
    ebeveyn.wait_window(pencere)
    return pencere.sonuc
