"""Panel: özet kartları, kritik stok ve onay bekleyen ayırtmalar."""
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout

from gui.ortak import (Kart, Sayfa, StatKart, Tablo, TUR_ETIKET, al, bilgi, dugme, dugme_satiri, etiket,
                       guvenli, para)
from gui.sayfalar.talepler import talep_detayi
from gui.stil import RENK


class PanelSayfasi(Sayfa):
    ALT_BASLIK = "Dükkânının bugünkü durumu"

    def kur(self):
        izgara = QGridLayout()
        izgara.setSpacing(12)
        self.kartlar = {}
        for sira, (anahtar, baslik, renk, ikon_adi) in enumerate([
            ("cesit", "Parça çeşidi", RENK["yazi"], "parca"),
            ("deger", "Stok değeri", RENK["iyi"], "stok"),
            ("kritik", "Kritik stokta", RENK["kotu"], "uyari"),
            ("bekleyen", "Bekleyen ayırtma", RENK["vurgu"], "ayirt"),
            ("alacak", "Toplam alacağın", RENK["iyi"], "hesap"),
            ("borc", "Toplam borcun", RENK["kotu"], "hesap"),
        ]):
            kart = StatKart(baslik, renk, ikon_adi)
            self.kartlar[anahtar] = kart
            izgara.addWidget(kart, sira // 3, sira % 3)
            izgara.setColumnStretch(sira % 3, 1)
        self.govde.addLayout(izgara)

        alt = QHBoxLayout()
        alt.setSpacing(14)
        kart = Kart()
        kart.icerik.addWidget(etiket("Kritik stoktaki parçalar", "bolum"))
        self.kritik = Tablo([("Kod", 90, "sol"), ("Parça", 0, "sol"),
                             ("Adet", 60, "orta"), ("Kritik", 60, "orta")])
        kart.icerik.addWidget(self.kritik)
        kart.icerik.addLayout(dugme_satiri(
            dugme("Stoğa git", None, lambda: self.ana.goster("stok"), "stok"),
            dugme("Komşularda ara", None, lambda: self.ana.goster("ag"), "ara")))
        alt.addWidget(kart, 1)

        kart = Kart()
        kart.icerik.addWidget(etiket("Onayını bekleyen ayırtmalar", "bolum"))
        self.bekleyen = Tablo([("İsteyen", 0, "sol"), ("Parça", 0, "sol"),
                               ("Adet", 50, "orta"), ("Tür", 90, "sol")])
        self.bekleyen.cift_tiklaninca(self._buyut)
        kart.icerik.addWidget(self.bekleyen)
        kart.icerik.addLayout(dugme_satiri(
            dugme("Büyüt", None, self._buyut, "buyut"),
            dugme("Onayla", "vurgu", self._onayla, "onay"),
            dugme("Reddet", "tehlike", self._reddet, "red"),
            dugme("Tümü", None, lambda: self.ana.goster("talepler"))))
        alt.addWidget(kart, 1)
        self.govde.addLayout(alt, 1)

    def yenile(self):
        ad = str(al(self.ana.usta, "ad_soyad")).split(" ")[0]
        self.baslik_yaz(f"Hoş geldin, {ad} usta")
        uid = self.usta_id
        _, parcalar = guvenli(self, self.servis.parca_listele, usta_id=uid)
        _, kritikler = guvenli(self, self.servis.kritik_parcalar, usta_id=uid)
        _, deger = guvenli(self, self.servis.stok_degeri, usta_id=uid)
        _, gelen = guvenli(self, self.servis.gelen_talepler, usta_id=uid)
        _, toplamlar = guvenli(self, self.servis.hesap_toplamlari, usta_id=uid)
        bekleyen = [t for t in (gelen or []) if al(t, "durum") == "BEKLIYOR"]
        alacak, borc = toplamlar or (0, 0)

        self.kartlar["cesit"].say(len(parcalar or []))
        self.kartlar["deger"].say(deger or 0, para)
        self.kartlar["kritik"].say(len(kritikler or []))
        self.kartlar["bekleyen"].say(len(bekleyen))
        self.kartlar["alacak"].say(alacak, para)
        self.kartlar["borc"].say(borc, para)

        self.kritik.doldur(kritikler, lambda p: (
            al(p, "kod"), al(p, "ad"), al(p, "adet"), al(p, "min_stok")),
            renk=lambda _p: RENK["kotu"], bos_mesaj="Kritik seviyede parça yok.")
        self.bekleyen.doldur(bekleyen, lambda t: (
            al(t, "isteyen_dukkan"), al(t, "parca_ad"), al(t, "adet"),
            TUR_ETIKET.get(al(t, "tur"), al(t, "tur"))), bos_mesaj="Bekleyen ayırtma yok.")

    def talep_islemi(self, talep, islem):
        self.ana.sayfalar["talepler"].talep_islemi(talep, islem)
        self.yenile()

    def _secili(self):
        talep = self.bekleyen.secili()
        if talep is None:
            bilgi(self, "İstek seçilmedi", "Önce listeden bir istek seçin.")
        return talep

    def _buyut(self):
        talep = self._secili()
        if talep is not None:
            talep_detayi(self, talep, gelen=True)

    def _onayla(self):
        talep = self._secili()
        if talep is not None:
            self.talep_islemi(talep, "onay")

    def _reddet(self):
        talep = self._secili()
        if talep is not None:
            self.talep_islemi(talep, "red")
