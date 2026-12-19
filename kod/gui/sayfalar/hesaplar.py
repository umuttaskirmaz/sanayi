"""Hesaplar: esnaf arası cari hesap. Solda dükkân bazında bakiye, sağda seçili hesabın hareketleri."""
from PyQt6.QtWidgets import QHBoxLayout

from gui.alanlar import HAREKET_DUZENLE_ALANLARI, HESAP_ISLEM_SECENEKLERI
from gui.ortak import (Kart, Sayfa, StatKart, Tablo, al, bilgi, dugme, dugme_satiri, etiket,
                       form_ac, guvenli, onayla, para)
from gui.stil import RENK


class HesaplarSayfasi(Sayfa):
    BASLIK = "Hesaplar"
    ALT_BASLIK = "Esnaf arası borç–alacak takibi · satış onayları otomatik yazılır"

    def kur(self):
        self.ust_sag.addWidget(dugme("Hesap hareketi", "vurgu", self._ekle, "arti"))
        ozet = QHBoxLayout()
        ozet.setSpacing(12)
        self.k_alacak = StatKart("Toplam alacağın", RENK["iyi"], "hesap")
        self.k_borc = StatKart("Toplam borcun", RENK["kotu"], "hesap")
        self.k_net = StatKart("Net durum", RENK["yazi"], "panel")
        for kart in (self.k_alacak, self.k_borc, self.k_net):
            ozet.addWidget(kart, 1)
        self.govde.addLayout(ozet)

        satir = QHBoxLayout()
        satir.setSpacing(14)
        sol = Kart()
        sol.icerik.addWidget(etiket("Dükkânlarla hesabın", "bolum"))
        self.cariler = Tablo([("Dükkân", 0, "sol"), ("Bakiye", 115, "sag"), ("Durum", 100, "sol")])
        self.cariler.itemSelectionChanged.connect(self._hareketleri_goster)
        sol.icerik.addWidget(self.cariler)
        satir.addWidget(sol, 4)

        sag = Kart()
        self.hareket_baslik = etiket("Hareketler", "bolum")
        sag.icerik.addWidget(self.hareket_baslik)
        self.hareketler = Tablo([("Tarih", 125, "sol"), ("İşlem", 130, "sol"),
                                 ("Tutar", 115, "sag"), ("Açıklama", 0, "sol")])
        self.hareketler.cift_tiklaninca(self._duzenle)
        sag.icerik.addWidget(self.hareketler)
        sag.icerik.addLayout(dugme_satiri(
            dugme("Düzenle", None, self._duzenle, "kalem"),
            dugme("Sil", "tehlike", self._sil, "cop"),
            dugme("Mesaj at", None, self._mesaj, "mesaj")))
        satir.addWidget(sag, 6)
        self.govde.addLayout(satir, 1)
        self._secili_id = None

    def ac(self, diger_usta_id=None, **_):
        if diger_usta_id is not None:
            self._secili_id = diger_usta_id
        self.yenile()

    def yenile(self):
        secili = self.cariler.secili()
        if secili is not None:
            self._secili_id = al(secili, "id")
        _, hesaplar = guvenli(self, self.servis.cari_hesaplar, usta_id=self.usta_id)
        hesaplar = hesaplar or []
        alacak = sum(h.bakiye for h in hesaplar if h.bakiye > 0)
        borc = -sum(h.bakiye for h in hesaplar if h.bakiye < 0)
        self.k_alacak.say(alacak, para)
        self.k_borc.say(borc, para)
        self.k_net.say(alacak - borc, lambda v: para(v, isaretli=True))

        self.cariler.blockSignals(True)
        self.cariler.doldur(hesaplar, lambda h: (
            al(h, "dukkan_adi"), (para(h.bakiye, isaretli=True), h.bakiye), h.durum()),
            renk=lambda h: RENK["iyi"] if h.bakiye > 0 else RENK["kotu"] if h.bakiye < 0 else RENK["soluk"],
            bos_mesaj="Hiçbir dükkânla hesabın yok.")
        if not self.cariler.kayit_sec(lambda h: al(h, "id") == self._secili_id) and self.cariler.rowCount():
            self.cariler.selectRow(0)
        self.cariler.blockSignals(False)
        self._hareketleri_goster()

    def _hareketleri_goster(self):
        hesap = self.cariler.secili()
        if hesap is None:
            self.hareket_baslik.setText("Hareketler")
            self.hareketler.doldur([], lambda h: (), bos_mesaj="Soldan bir dükkân seç.")
            return
        self._secili_id = al(hesap, "id")
        self.hareket_baslik.setText(f"{al(hesap, 'dukkan_adi')} ile hesap  ·  {hesap.durum()}")
        uid = self.usta_id

        def islem_adi(h):
            if h.tur == "BORC":
                return "Borç yazıldı" if h.alacakli_usta_id == uid else "Borçlandım"
            return "Ödeme aldım" if h.alacakli_usta_id == uid else "Ödeme yaptım"

        self.hareketler.doldur(hesap.hareketler, lambda h: (
            str(h.tarih)[:16], islem_adi(h) + ("  (satış)" if h.otomatik_mi() else ""),
            (para(h.etkisi(uid), isaretli=True), h.etkisi(uid)), h.aciklama),
            renk=lambda h: RENK["iyi"] if h.etkisi(uid) > 0 else RENK["kotu"])

    def _ekle(self):
        _, ustalar = guvenli(self, self.servis.usta_listele)
        digerleri = [(al(u, "id"), al(u, "dukkan_adi")) for u in (ustalar or [])
                     if al(u, "id") != self.usta_id]
        if not digerleri:
            bilgi(self, "Dükkân yok", "Hesap tutabileceğin başka dükkân kayıtlı değil.")
            return
        alanlar = [
            {"anahtar": "diger_usta_id", "etiket": "Dükkân", "tur": "secim", "secenekler": digerleri},
            {"anahtar": "islem", "etiket": "İşlem", "tur": "secim", "secenekler": HESAP_ISLEM_SECENEKLERI},
            {"anahtar": "tutar", "etiket": "Tutar", "tur": "ondalik"},
            {"anahtar": "aciklama", "etiket": "Açıklama", "zorunlu": False, "ipucu": "örn. Nakit, havale"},
        ]
        veri = form_ac(self, "Hesap hareketi", alanlar,
                       baslangic={"diger_usta_id": self._secili_id, "islem": "ODEME_ALDIM"})
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.hareket_ekle, usta_id=self.usta_id, **veri)
        if basarili:
            self._secili_id = veri["diger_usta_id"]
            self.cariler.clearSelection()
            self.yenile()
            self.bildir("Hesap hareketi kaydedildi.")

    def _secili_hareket(self):
        hareket = self.hareketler.secili()
        if hareket is None:
            bilgi(self, "Hareket seçilmedi", "Önce sağdaki listeden bir hareket seçin.")
        return hareket

    def _duzenle(self):
        hareket = self._secili_hareket()
        if hareket is None:
            return
        veri = form_ac(self, "Hareketi düzenle", HAREKET_DUZENLE_ALANLARI, baslangic=hareket)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.hareket_guncelle, hareket_id=al(hareket, "id"),
                              usta_id=self.usta_id, **veri)
        if basarili:
            self.yenile()
            self.bildir("Hareket güncellendi.")

    def _sil(self):
        hareket = self._secili_hareket()
        if hareket is None:
            return
        if not onayla(self, "Hareketi sil", f"{para(hareket.tutar)} tutarındaki kayıt silinsin mi?"):
            return
        basarili, _ = guvenli(self, self.servis.hareket_sil, hareket_id=al(hareket, "id"),
                              usta_id=self.usta_id)
        if basarili:
            self.yenile()
            self.bildir("Hareket silindi.")

    def _mesaj(self):
        if self._secili_id is not None:
            self.ana.goster("mesajlar", diger_usta_id=self._secili_id)
