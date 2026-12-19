"""Arananlar Panosu: sanayide bulunamayan parçalar için ilan ver."""
from gui.alanlar import ILAN_ALANLARI
from gui.ortak import (Kart, Sayfa, Tablo, al, bilgi, detay_ac, dugme, dugme_satiri, form_ac, guvenli,
                       onayla)
from gui.stil import RENK


class PanoSayfasi(Sayfa):
    BASLIK = "Arananlar Panosu"
    ALT_BASLIK = "Kimsede bulunamayan parçalar · turuncu satırlar senin ilanların"

    def kur(self):
        self.ust_sag.addWidget(dugme("İlan ver", "vurgu", self._ekle, "arti"))
        kart = Kart()
        self.tablo = Tablo([("Tarih", 125, "sol"), ("Dükkân", 170, "sol"),
                            ("Aranan parça", 230, "sol"), ("Açıklama", 0, "sol")])
        self.tablo.cift_tiklaninca(self._buyut)
        kart.icerik.addWidget(self.tablo)
        kart.icerik.addLayout(dugme_satiri(
            dugme("Büyüt", None, self._buyut, "buyut"),
            dugme("Bende var, yaz", "vurgu", self._mesaj, "mesaj"),
            dugme("Düzenle", None, self._duzenle, "kalem"),
            dugme("Kaldır", "tehlike", self._sil, "cop")))
        self.govde.addWidget(kart, 1)

    def yenile(self):
        _, ilanlar = guvenli(self, self.servis.ilan_listele)
        self.tablo.doldur(ilanlar, lambda i: (
            str(al(i, "tarih"))[:16], al(i, "dukkan_adi"), al(i, "aranan"), al(i, "aciklama")),
            renk=lambda i: RENK["vurgu_koyu"] if i.sahibi_mi(self.usta_id) else None,
            bos_mesaj="Panoda ilan yok.")

    def _secili(self):
        ilan = self.tablo.secili()
        if ilan is None:
            bilgi(self, "İlan seçilmedi", "Önce listeden bir ilan seçin.")
        return ilan

    def _buyut(self):
        ilan = self._secili()
        if ilan is None:
            return
        if ilan.sahibi_mi(self.usta_id):
            dugmeler = [("Düzenle", None, "kalem", lambda: self._duzenle(ilan)),
                        ("Kaldır", "tehlike", "cop", lambda: self._sil(ilan))]
        else:
            dugmeler = [("Bende var, yaz", "vurgu", "mesaj", lambda: self._mesaj(ilan))]
        detay_ac(self, al(ilan, "aranan"), ust="Arananlar panosu ilanı",
                 rozet=("Senin ilanın", RENK["vurgu"]) if ilan.sahibi_mi(self.usta_id) else None,
                 alanlar=[("İlanı veren", al(ilan, "dukkan_adi")), ("Telefon", al(ilan, "telefon")),
                          ("Tarih", str(al(ilan, "tarih"))[:16])],
                 uzun_baslik="Açıklama", uzun_metin=al(ilan, "aciklama"), dugmeler=dugmeler)

    def _ekle(self):
        veri = form_ac(self, "Arananlar panosuna ilan", ILAN_ALANLARI, kaydet_metni="Yayınla")
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.ilan_ekle, usta_id=self.usta_id, **veri)
        if basarili:
            self.yenile()
            self.bildir("İlan panoya asıldı.")

    def _duzenle(self, ilan=None):
        ilan = ilan or self._secili()
        if ilan is None:
            return
        veri = form_ac(self, "İlanı düzenle", ILAN_ALANLARI, baslangic=ilan)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.ilan_guncelle, ilan_id=al(ilan, "id"),
                              usta_id=self.usta_id, **veri)
        if basarili:
            self.yenile()
            self.bildir("İlan güncellendi.")

    def _sil(self, ilan=None):
        ilan = ilan or self._secili()
        if ilan is None:
            return
        if not onayla(self, "İlanı kaldır", f"“{al(ilan, 'aranan')}” ilanı panodan kaldırılsın mı?"):
            return
        basarili, _ = guvenli(self, self.servis.ilan_sil, ilan_id=al(ilan, "id"), usta_id=self.usta_id)
        if basarili:
            self.yenile()
            self.bildir("İlan kaldırıldı.")

    def _mesaj(self, ilan=None):
        ilan = ilan or self._secili()
        if ilan is None:
            return
        if ilan.sahibi_mi(self.usta_id):
            bilgi(self, "Senin ilanın", "Bu ilanı sen verdin.")
            return
        self.ana.goster("mesajlar", diger_usta_id=al(ilan, "usta_id"),
                        taslak=f"Merhaba, panodaki “{al(ilan, 'aranan')}” ilanın için yazıyorum. ")
