"""2. pencere: sol menü + sayfalar (QStackedWidget) + durum çubuğu."""
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow,
                             QStackedWidget, QVBoxLayout, QWidget)

from gui.ortak import al, dugme, logo
from gui.sayfalar import (AgSayfasi, HesaplarSayfasi, MesajlarSayfasi, PanelSayfasi,
                          PanoSayfasi, StokSayfasi, TaleplerSayfasi, UstalarSayfasi)

MENU = [
    ("panel", "◧   Panel", PanelSayfasi),
    ("stok", "▤   Stoğum", StokSayfasi),
    ("ag", "⌕   Parça Ara / Ayırt", AgSayfasi),
    ("talepler", "⇄   Ayırtmalar", TaleplerSayfasi),
    ("mesajlar", "✉   Mesajlar", MesajlarSayfasi),
    ("hesaplar", "₺   Hesaplar", HesaplarSayfasi),
    ("pano", "✎   Arananlar Panosu", PanoSayfasi),
    ("ustalar", "☰   Esnaf Rehberi", UstalarSayfasi),
]


class AnaPencere(QMainWindow):
    def __init__(self, uygulama, usta):
        super().__init__()
        self.uyg = uygulama
        self.servis = uygulama.servis
        self.usta = usta
        self.setWindowTitle(f"Sanayi Esnaf Sistemi — {al(usta, 'dukkan_adi')}")
        self.resize(1260, 780)
        self.setMinimumSize(1080, 660)

        merkez = QWidget()
        duzen = QHBoxLayout(merkez)
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.setSpacing(0)
        duzen.addWidget(self._yan_menu())
        self.yigin = QStackedWidget()
        self.yigin.setObjectName("zemin")
        duzen.addWidget(self.yigin, 1)
        self.setCentralWidget(merkez)

        self.sayfalar = {}
        for anahtar, _metin, sinif in MENU:
            sayfa = sinif(self)
            self.sayfalar[anahtar] = sayfa
            self.yigin.addWidget(sayfa)
        self.statusBar().showMessage("Hazır.")
        self.goster("panel")

    def _yan_menu(self):
        yan = QFrame()
        yan.setObjectName("yanMenu")
        yan.setFixedWidth(240)
        duzen = QVBoxLayout(yan)
        duzen.setContentsMargins(0, 22, 0, 16)
        duzen.setSpacing(0)
        ust = QHBoxLayout()
        ust.setContentsMargins(22, 0, 14, 16)
        ust.setSpacing(10)
        ust.addWidget(logo(30))
        marka = QLabel("SANAYİ ESNAF")
        marka.setObjectName("marka")
        ust.addWidget(marka)
        ust.addStretch()
        duzen.addLayout(ust)

        kimlik = QFrame()
        kimlik.setObjectName("kimlik")
        kd = QVBoxLayout(kimlik)
        kd.setContentsMargins(14, 10, 14, 10)
        kd.setSpacing(2)
        self.kimlik_ad = QLabel()
        self.kimlik_ad.setStyleSheet("font-weight:bold; font-size:11pt;")
        self.kimlik_ad.setWordWrap(True)
        self.kimlik_alt = QLabel()
        self.kimlik_alt.setObjectName("kimlikAlt")
        self.kimlik_alt.setWordWrap(True)
        kd.addWidget(self.kimlik_ad)
        kd.addWidget(self.kimlik_alt)
        kutu = QHBoxLayout()
        kutu.setContentsMargins(14, 0, 14, 16)
        kutu.addWidget(kimlik)
        duzen.addLayout(kutu)
        self.kimligi_yaz()

        self.menu_grubu = QButtonGroup(self)
        self.menu_dugmeleri = {}
        for anahtar, metin, _sinif in MENU:
            btn = dugme(metin)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _d, a=anahtar: self.goster(a))
            self.menu_grubu.addButton(btn)
            self.menu_dugmeleri[anahtar] = btn
            duzen.addWidget(btn)
        duzen.addStretch()
        cikis = dugme("⏻   Dükkân değiştir", None, self.uyg.giris_goster)
        cikis.setStyleSheet("font-size:10pt;")
        duzen.addWidget(cikis)
        return yan

    def kimligi_yaz(self):
        self.kimlik_ad.setText(al(self.usta, "dukkan_adi"))
        self.kimlik_alt.setText(f"{al(self.usta, 'ad_soyad')} · {al(self.usta, 'uzmanlik')}")

    def goster(self, anahtar, **secenekler):
        self.menu_dugmeleri[anahtar].setChecked(True)
        sayfa = self.sayfalar[anahtar]
        self.yigin.setCurrentWidget(sayfa)
        sayfa.ac(**secenekler)
        self.rozetleri_guncelle()

    def rozetleri_guncelle(self):
        """Menüde onay bekleyen ayırtma ve okunmamış mesaj sayısını gösterir."""
        try:
            gelen = self.servis.gelen_talepler(usta_id=self.usta.id)
            bekleyen = sum(1 for t in gelen if al(t, "durum") == "BEKLIYOR")
            okunmamis = self.servis.okunmamis_mesaj_sayisi(usta_id=self.usta.id)
        except Exception:
            bekleyen = okunmamis = 0
        for anahtar, sayi in (("talepler", bekleyen), ("mesajlar", okunmamis)):
            temel = next(m for a, m, _s in MENU if a == anahtar)
            self.menu_dugmeleri[anahtar].setText(f"{temel}   ● {sayi}" if sayi else temel)

    def bildir(self, mesaj):
        self.statusBar().showMessage("✓  " + mesaj, 6000)
        self.rozetleri_guncelle()

    def usta_guncellendi(self):
        for usta in self.servis.usta_listele():
            if usta.id == self.usta.id:
                self.usta = usta
        self.kimligi_yaz()
        self.setWindowTitle(f"Sanayi Esnaf Sistemi — {al(self.usta, 'dukkan_adi')}")

    def dukkan_silindi(self):
        QTimer.singleShot(0, self.uyg.giris_goster)
