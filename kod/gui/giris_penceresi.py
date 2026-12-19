"""1. pencere: dükkân seçimi / yeni dükkân kaydı."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from gui.alanlar import USTA_ALANLARI
from gui.cizim import DisliZemin, YuklemeKatmani
from gui.ortak import Kart, logo, Tablo, al, bilgi, dugme, dugme_satiri, etiket, form_ac, guvenli
from gui.stil import RENK


class GirisPenceresi(QWidget):
    def __init__(self, uygulama):
        super().__init__()
        self.uyg = uygulama
        self.servis = uygulama.servis
        self.setWindowTitle("Sanayi Esnaf Sistemi — Giriş")
        self.setObjectName("zemin")
        self.resize(1260, 780)
        self.setMinimumSize(980, 620)
        self._yukleme = None

        duzen = QHBoxLayout(self)
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.setSpacing(0)
        duzen.addWidget(self._sol_panel())
        duzen.addLayout(self._sag_panel(), 1)
        self.yenile()

    def _sol_panel(self):
        panel = DisliZemin(RENK["yan"])
        panel.setObjectName("yanMenu")
        panel.setFixedWidth(400)
        duzen = QVBoxLayout(panel)
        duzen.setContentsMargins(44, 40, 40, 40)
        duzen.addStretch()
        duzen.addWidget(logo(78, donsun=True))
        duzen.addSpacing(10)
        marka = QLabel("SANAYİ ESNAF\nSİSTEMİ")
        marka.setStyleSheet("font-size:24pt; font-weight:bold; color:white;")
        duzen.addWidget(marka)
        alt = QLabel("Sanayi sitesinin ortak deposu")
        alt.setStyleSheet(f"font-size:11pt; color:{RENK['yan_yazi']};")
        duzen.addWidget(alt)
        duzen.addSpacing(26)
        for baslik, aciklama in [
            ("Stoğunu tut", "Rafındaki her parça, kritik seviyesiyle birlikte."),
            ("Komşunda ara, ayırt", "Sende olmayan parçayı yan dükkândan ayırt."),
            ("Mesajlaş", "Esnafla uygulama içinden yazış."),
            ("Hesabını bil", "Kim kime ne kadar borçlu, tek bakışta."),
        ]:
            madde = QFrame()
            madde.setStyleSheet(f"border-left:3px solid {RENK['vurgu']}; background: transparent;")
            md = QVBoxLayout(madde)
            md.setContentsMargins(12, 2, 0, 2)
            md.setSpacing(0)
            b = QLabel(baslik)
            b.setStyleSheet("border:none; color:white; font-weight:bold;")
            a = QLabel(aciklama)
            a.setStyleSheet(f"border:none; color:{RENK['yan_yazi']}; font-size:9pt;")
            md.addWidget(b)
            md.addWidget(a)
            duzen.addWidget(madde)
            duzen.addSpacing(8)
        duzen.addStretch()
        return panel

    def _sag_panel(self):
        duzen = QVBoxLayout()
        duzen.setContentsMargins(46, 40, 46, 40)
        ust = etiket("HOŞ GELDİN", "detayUst")
        duzen.addWidget(ust)
        duzen.addWidget(etiket("Dükkânını seç", "baslik"))
        duzen.addWidget(etiket("Listeden dükkânını seçip giriş yap ya da sanayiye yeni dükkân ekle.",
                               "altBaslik"))
        duzen.addSpacing(12)
        kart = Kart()
        self.tablo = Tablo([("Dükkân", 220, "sol"), ("Usta", 170, "sol"),
                            ("Uzmanlık", 140, "sol"), ("Konum", 0, "sol")])
        self.tablo.cift_tiklaninca(self._giris)
        kart.icerik.addWidget(self.tablo)
        satir = dugme_satiri(dugme("Yeni dükkân kaydı", None, self._yeni, "arti"))
        giris = dugme("Giriş yap  →", "vurgu", self._giris)
        giris.setMinimumWidth(150)
        satir.addWidget(giris)
        kart.icerik.addLayout(satir)
        duzen.addWidget(kart, 1)
        return duzen

    def yenile(self):
        basarili, ustalar = guvenli(self, self.servis.usta_listele)
        self.tablo.doldur(ustalar if basarili else [], lambda u: (
            al(u, "dukkan_adi"), al(u, "ad_soyad"), al(u, "uzmanlik"), al(u, "adres")),
            bos_mesaj="Henüz kayıtlı dükkân yok. “Yeni dükkân kaydı” ile başlayın.")
        if self.tablo.rowCount():
            self.tablo.selectRow(0)

    def _giris(self):
        usta = self.tablo.secili()
        if usta is None:
            bilgi(self, "Dükkân seçilmedi", "Önce listeden bir dükkân seçin.")
            return
        if self._yukleme is not None:
            return
        if not self.uyg.animasyonlu:
            self.uyg.ana_goster(usta)
            return
        # giriş animasyonu: dönen motor, bitince ana pencere açılır
        self._yukleme = YuklemeKatmani(self, f"{al(usta, 'dukkan_adi')} açılıyor",
                                       lambda: self.uyg.ana_goster(usta))

    def _yeni(self):
        veri = form_ac(self, "Yeni dükkân kaydı", USTA_ALANLARI)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.usta_ekle, **veri)
        if basarili:
            self.yenile()

    def resizeEvent(self, olay):
        super().resizeEvent(olay)
        if self._yukleme is not None:
            self._yukleme.setGeometry(self.rect())

    def keyPressEvent(self, olay):
        if olay.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self._giris()
        else:
            super().keyPressEvent(olay)
