"""Panel: özet kartları, kritik stok ve onay bekleyen ayırtmalar."""
from PyQt6.QtWidgets import QGridLayout, QHBoxLayout

from gui.ortak import (Kart, Sayfa, StatKart, Tablo, TUR_ETIKET, al, dugme, dugme_satiri, etiket,
                       guvenli, para)
from gui.stil import RENK


class PanelSayfasi(Sayfa):
    ALT_BASLIK = "Dükkânının bugünkü durumu"

    def kur(self):
        izgara = QGridLayout()
        izgara.setSpacing(12)
        self.kartlar = {}
        for sira, (anahtar, baslik, renk) in enumerate([
            ("cesit", "Parça çeşidi", RENK["yazi"]),
            ("deger", "Stok değeri", RENK["iyi"]),
            ("kritik", "Kritik stokta", RENK["kotu"]),
            ("bekleyen", "Bekleyen ayırtma", RENK["vurgu"]),
            ("alacak", "Toplam alacağın", RENK["iyi"]),
            ("borc", "Toplam borcun", RENK["kotu"]),
        ]):
            kart = StatKart(baslik, renk)
            self.kartlar[anahtar] = kart
            izgara.addWidget(kart, 0, sira)
            izgara.setColumnStretch(sira, 1)
        self.govde.addLayout(izgara)

        alt = QHBoxLayout()
        alt.setSpacing(14)
        kart = Kart()
        kart.icerik.addWidget(etiket("Kritik stoktaki parçalar", "bolum"))
        self.kritik = Tablo([("Kod", 90, "sol"), ("Parça", 0, "sol"),
                             ("Adet", 60, "orta"), ("Kritik", 60, "orta")])
        kart.icerik.addWidget(self.kritik)
        kart.icerik.addLayout(dugme_satiri(
            dugme("Stoğa git", None, lambda: self.ana.goster("stok")),
            dugme("Komşularda ara", None, lambda: self.ana.goster("ag"))))
        alt.addWidget(kart, 1)

        kart = Kart()
        kart.icerik.addWidget(etiket("Onayını bekleyen ayırtmalar", "bolum"))
        self.bekleyen = Tablo([("İsteyen", 0, "sol"), ("Parça", 0, "sol"),
                               ("Adet", 50, "orta"), ("Tür", 90, "sol")])
        kart.icerik.addWidget(self.bekleyen)
        kart.icerik.addLayout(dugme_satiri(
            dugme("✓  Onayla", "vurgu", self._onayla),
            dugme("✕  Reddet", "tehlike", self._reddet),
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

        self.kartlar["cesit"].yaz(len(parcalar or []))
        self.kartlar["deger"].yaz(para(deger or 0))
        self.kartlar["kritik"].yaz(len(kritikler or []))
        self.kartlar["bekleyen"].yaz(len(bekleyen))
        self.kartlar["alacak"].yaz(para(alacak))
        self.kartlar["borc"].yaz(para(borc))

        self.kritik.doldur(kritikler, lambda p: (
            al(p, "kod"), al(p, "ad"), al(p, "adet"), al(p, "min_stok")),
            renk=lambda _p: RENK["kotu"], bos_mesaj="Kritik seviyede parça yok. 👍")
        self.bekleyen.doldur(bekleyen, lambda t: (
            al(t, "isteyen_dukkan"), al(t, "parca_ad"), al(t, "adet"),
            TUR_ETIKET.get(al(t, "tur"), al(t, "tur"))), bos_mesaj="Bekleyen ayırtma yok.")

    def _islem(self, metot, mesaj):
        talep = self.bekleyen.secili()
        if talep is None:
            return
        basarili, _ = guvenli(self, metot, talep_id=al(talep, "id"))
        if basarili:
            self.yenile()
            self.bildir(mesaj)

    def _onayla(self):
        self._islem(self.servis.talep_onayla, "Ayırtma onaylandı, stoğun güncellendi.")

    def _reddet(self):
        self._islem(self.servis.talep_reddet, "Ayırtma reddedildi.")
