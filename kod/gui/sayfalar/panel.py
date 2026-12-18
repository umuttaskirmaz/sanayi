"""Panel: özet kartları, kritik stok ve onay bekleyen talepler."""
import tkinter as tk
from tkinter import ttk

from gui.tema import RENK, FONT
from gui.yardimci import Tablo, al, para, guvenli, kart, dugme_satiri, TUR_ETIKET
from gui.sayfalar.temel import Sayfa


class PanelSayfasi(Sayfa):
    ALT_BASLIK = "Dükkânının bugünkü durumu"

    def baslik(self):
        ad = str(al(self.ana.usta, "ad_soyad", "")).split(" ")[0]
        return f"Hoş geldin, {ad} usta" if ad else "Panel"

    def kur(self):
        self.kartlar = tk.Frame(self.govde, bg=RENK["zemin"])
        self.kartlar.pack(fill="x", pady=(0, 16))
        self._sayilar = {}
        for sira, (anahtar, etiket, renk) in enumerate([
            ("cesit", "Parça çeşidi", RENK["yazi"]),
            ("deger", "Stok değeri", RENK["iyi"]),
            ("kritik", "Kritik stokta", RENK["kotu"]),
            ("bekleyen", "Onay bekleyen talep", RENK["vurgu"]),
        ]):
            dis, ic = kart(self.kartlar)
            dis.grid(row=0, column=sira, sticky="nsew", padx=(0 if sira == 0 else 12, 0))
            self.kartlar.columnconfigure(sira, weight=1, uniform="kart")
            tk.Frame(ic, bg=renk, height=4).pack(fill="x")
            tk.Label(ic, text=etiket.upper(), bg=RENK["kart"], fg=RENK["soluk"],
                     font=(FONT, 8, "bold"), anchor="w").pack(fill="x", padx=18, pady=(14, 0))
            sayi = tk.Label(ic, text="–", bg=RENK["kart"], fg=renk, font=(FONT, 24, "bold"),
                            anchor="w")
            sayi.pack(fill="x", padx=18, pady=(0, 14))
            self._sayilar[anahtar] = sayi

        alt = tk.Frame(self.govde, bg=RENK["zemin"])
        alt.pack(fill="both", expand=True)
        alt.columnconfigure(0, weight=1, uniform="alt")
        alt.columnconfigure(1, weight=1, uniform="alt")
        alt.rowconfigure(0, weight=1)

        dis, ic = kart(alt)
        dis.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ttk.Label(ic, text="Kritik stoktaki parçalar", style="Bolum.TLabel").pack(
            anchor="w", padx=16, pady=(14, 8))
        self.kritik_tablo = Tablo(ic, [
            ("kod", "Kod", 90, "w"), ("ad", "Parça", 170, "w"),
            ("adet", "Adet", 55, "center"), ("min", "Kritik", 55, "center"),
        ], yukseklik=8)
        self.kritik_tablo.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        dugme_satiri(ic, [("Stoğa git", lambda: self.ana.goster("stok"), "Ikincil.TButton"),
                          ("Ağda ara", lambda: self.ana.goster("ag"), "Ikincil.TButton")]
                     ).pack(anchor="w", padx=16, pady=(0, 14))

        dis, ic = kart(alt)
        dis.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ttk.Label(ic, text="Onayını bekleyen talepler", style="Bolum.TLabel").pack(
            anchor="w", padx=16, pady=(14, 8))
        self.talep_tablo = Tablo(ic, [
            ("dukkan", "İsteyen", 130, "w"), ("parca", "Parça", 140, "w"),
            ("adet", "Adet", 50, "center"), ("tur", "Tür", 85, "w"),
        ], yukseklik=8)
        self.talep_tablo.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        dugme_satiri(ic, [("Onayla", self._onayla, "Vurgu.TButton"),
                          ("Reddet", self._reddet, "Tehlike.TButton"),
                          ("Tüm talepler", lambda: self.ana.goster("talepler"), "Ikincil.TButton")]
                     ).pack(anchor="w", padx=16, pady=(0, 14))

    def yenile(self):
        _, parcalar = guvenli(self, self.servis.parca_listele, usta_id=self.usta_id)
        _, kritikler = guvenli(self, self.servis.kritik_parcalar, usta_id=self.usta_id)
        _, deger = guvenli(self, self.servis.stok_degeri, usta_id=self.usta_id)
        _, gelen = guvenli(self, self.servis.gelen_talepler, usta_id=self.usta_id)
        bekleyen = [t for t in (gelen or []) if al(t, "durum") == "BEKLIYOR"]

        self._sayilar["cesit"].configure(text=str(len(parcalar or [])))
        self._sayilar["deger"].configure(text=para(deger or 0))
        self._sayilar["kritik"].configure(text=str(len(kritikler or [])))
        self._sayilar["bekleyen"].configure(text=str(len(bekleyen)))

        self.kritik_tablo.doldur(kritikler, lambda p: (
            al(p, "kod"), al(p, "ad"), al(p, "adet"), al(p, "min_stok")),
            etiket=lambda _p: "kritik", bos_mesaj="Kritik seviyede parça yok. 👍")
        self.talep_tablo.doldur(bekleyen, lambda t: (
            al(t, "isteyen_dukkan"), al(t, "parca_ad"), al(t, "adet"),
            TUR_ETIKET.get(al(t, "tur"), al(t, "tur"))),
            bos_mesaj="Bekleyen talep yok.")

    def _onayla(self):
        talep = self.talep_tablo.secili()
        if talep is None:
            return
        basarili, _ = guvenli(self, self.servis.talep_onayla, talep_id=al(talep, "id"))
        if basarili:
            self.yenile()
            self.bildir(f"{al(talep, 'isteyen_dukkan')} talebi onaylandı.")

    def _reddet(self):
        talep = self.talep_tablo.secili()
        if talep is None:
            return
        basarili, _ = guvenli(self, self.servis.talep_reddet, talep_id=al(talep, "id"))
        if basarili:
            self.yenile()
            self.bildir("Talep reddedildi.")
