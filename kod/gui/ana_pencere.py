"""2. pencere: sol menü + sayfalar (QStackedWidget) + durum çubuğu + bildirim balonu."""
from PyQt6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter
from PyQt6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton,
                             QStackedWidget, QVBoxLayout, QWidget)

from gui.cizim import ikon_ciz
from gui.ortak import Bildirim, al, logo
from gui.sayfalar import (AgSayfasi, HesaplarSayfasi, MesajlarSayfasi, PanelSayfasi,
                          PanoSayfasi, StokSayfasi, TaleplerSayfasi, UstalarSayfasi)
from gui.stil import RENK

MENU = [
    ("panel", "Panel", "panel", PanelSayfasi),
    ("stok", "Stoğum", "stok", StokSayfasi),
    ("ag", "Parça Ara / Ayırt", "ara", AgSayfasi),
    ("talepler", "Ayırtmalar", "ayirt", TaleplerSayfasi),
    ("mesajlar", "Mesajlar", "mesaj", MesajlarSayfasi),
    ("hesaplar", "Hesaplar", "hesap", HesaplarSayfasi),
    ("pano", "Arananlar Panosu", "pano", PanoSayfasi),
    ("ustalar", "Esnaf Rehberi", "rehber", UstalarSayfasi),
]


class MenuDugmesi(QPushButton):
    """Sol menü düğmesi: kendi çizdiği ikon, yazı ve sağda sayı rozeti."""

    def __init__(self, metin, ikon_adi, secilebilir=True):
        super().__init__(metin)
        self.ikon_adi = ikon_adi
        self.rozet = 0
        self._ustunde = False
        self.setCheckable(secilebilir)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(44)

    def rozet_yaz(self, sayi):
        self.rozet = sayi
        self.update()

    def enterEvent(self, olay):
        self._ustunde = True
        self.update()
        super().enterEvent(olay)

    def leaveEvent(self, olay):
        self._ustunde = False
        self.update()
        super().leaveEvent(olay)

    def paintEvent(self, _olay):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        kutu = QRectF(self.rect()).adjusted(12, 3, -12, -3)
        secili = self.isChecked()
        if secili:
            egim = QLinearGradient(kutu.topLeft(), kutu.topRight())
            egim.setColorAt(0, QColor(RENK["vurgu"]))
            egim.setColorAt(1, QColor("#F0844A"))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(egim)
            p.drawRoundedRect(kutu, 9, 9)
        elif self._ustunde:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, 16))
            p.drawRoundedRect(kutu, 9, 9)
        renk = "white" if secili else ("#FFFFFF" if self._ustunde else RENK["yan_yazi"])
        ikon_ciz(p, self.ikon_adi, QRectF(kutu.left() + 14, kutu.center().y() - 10, 20, 20), renk)
        yazi = QFont("Segoe UI", 10)
        yazi.setBold(secili)
        p.setFont(yazi)
        p.setPen(QColor(renk))
        p.drawText(kutu.adjusted(46, 0, -40, 0), Qt.AlignmentFlag.AlignVCenter, self.text())
        if self.rozet:
            metin = str(self.rozet) if self.rozet < 100 else "99+"
            p.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            gen = max(22, p.fontMetrics().horizontalAdvance(metin) + 12)
            r = QRectF(kutu.right() - gen - 10, kutu.center().y() - 10, gen, 20)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("white") if secili else QColor(RENK["vurgu"]))
            p.drawRoundedRect(r, 10, 10)
            p.setPen(QColor(RENK["vurgu"]) if secili else QColor("white"))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, metin)


class YanMenu(QFrame):
    """Koyu, dikey degrade zeminli sol menü."""

    def paintEvent(self, _olay):
        p = QPainter(self)
        egim = QLinearGradient(0, 0, 0, self.height())
        egim.setColorAt(0, QColor("#25333A"))
        egim.setColorAt(1, QColor("#182126"))
        p.fillRect(self.rect(), egim)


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
        for anahtar, _metin, _ikon, sinif in MENU:
            sayfa = sinif(self)
            self.sayfalar[anahtar] = sayfa
            self.yigin.addWidget(sayfa)
        self.bildirim = Bildirim(self)
        self.statusBar().showMessage("Hazır.")
        self._gecis = None
        self.goster("panel")

    def _yan_menu(self):
        yan = YanMenu()
        yan.setObjectName("yanMenu")
        yan.setFixedWidth(250)
        duzen = QVBoxLayout(yan)
        duzen.setContentsMargins(0, 22, 0, 16)
        duzen.setSpacing(0)
        ust = QHBoxLayout()
        ust.setContentsMargins(22, 0, 14, 18)
        ust.setSpacing(10)
        ust.addWidget(logo(36, donsun=True))
        marka = QVBoxLayout()
        marka.setSpacing(0)
        b = QLabel("SANAYİ ESNAF")
        b.setObjectName("marka")
        a = QLabel("SİSTEMİ")
        a.setStyleSheet(f"color:{RENK['vurgu']}; font-size:8pt; font-weight:bold; letter-spacing:3px;")
        marka.addWidget(b)
        marka.addWidget(a)
        ust.addLayout(marka)
        ust.addStretch()
        duzen.addLayout(ust)

        kimlik = QFrame()
        kimlik.setObjectName("kimlik")
        kd = QHBoxLayout(kimlik)
        kd.setContentsMargins(12, 10, 12, 10)
        kd.setSpacing(10)
        self.avatar = QLabel()
        self.avatar.setFixedSize(38, 38)
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar.setStyleSheet(f"background:{RENK['vurgu']}; color:white; border-radius:19px;"
                                  "font-weight:bold; font-size:11pt;")
        kd.addWidget(self.avatar, 0, Qt.AlignmentFlag.AlignTop)
        yazilar = QVBoxLayout()
        yazilar.setSpacing(1)
        self.kimlik_ad = QLabel()
        self.kimlik_ad.setStyleSheet("font-weight:bold; font-size:10.5pt;")
        self.kimlik_ad.setWordWrap(True)
        self.kimlik_alt = QLabel()
        self.kimlik_alt.setObjectName("kimlikAlt")
        self.kimlik_alt.setWordWrap(True)
        yazilar.addWidget(self.kimlik_ad)
        yazilar.addWidget(self.kimlik_alt)
        kd.addLayout(yazilar, 1)
        kutu = QHBoxLayout()
        kutu.setContentsMargins(14, 0, 14, 14)
        kutu.addWidget(kimlik)
        duzen.addLayout(kutu)
        self.kimligi_yaz()

        bolum = QLabel("MENÜ")
        bolum.setStyleSheet("color:#6F7C82; font-size:8pt; font-weight:bold; padding-left:26px;"
                            "letter-spacing:2px;")
        duzen.addWidget(bolum)
        duzen.addSpacing(6)

        self.menu_grubu = QButtonGroup(self)
        self.menu_dugmeleri = {}
        for anahtar, metin, ikon_adi, _sinif in MENU:
            btn = MenuDugmesi(metin, ikon_adi)
            btn.clicked.connect(lambda _d, a=anahtar: self.goster(a))
            self.menu_grubu.addButton(btn)
            self.menu_dugmeleri[anahtar] = btn
            duzen.addWidget(btn)
        duzen.addStretch()
        cizgi = QFrame()
        cizgi.setFixedHeight(1)
        cizgi.setStyleSheet("background: rgba(255,255,255,20); margin: 0 18px;")
        duzen.addWidget(cizgi)
        duzen.addSpacing(8)
        cikis = MenuDugmesi("Dükkân değiştir", "cikis", secilebilir=False)
        cikis.clicked.connect(self.uyg.giris_goster)
        duzen.addWidget(cikis)
        return yan

    def kimligi_yaz(self):
        self.kimlik_ad.setText(al(self.usta, "dukkan_adi"))
        self.kimlik_alt.setText(f"{al(self.usta, 'ad_soyad')} · {al(self.usta, 'uzmanlik')}")
        harfler = "".join(k[0] for k in str(al(self.usta, "ad_soyad")).split()[:2]).upper()
        self.avatar.setText(harfler or "?")

    def goster(self, anahtar, **secenekler):
        self.menu_dugmeleri[anahtar].setChecked(True)
        sayfa = self.sayfalar[anahtar]
        degisti = self.yigin.currentWidget() is not sayfa
        self.yigin.setCurrentWidget(sayfa)
        sayfa.ac(**secenekler)
        self.rozetleri_guncelle()
        if degisti and self.isVisible():
            self._kaydir(sayfa)

    def _kaydir(self, sayfa):
        """Yeni sayfa sağdan hafifçe kayarak yerine oturur."""
        if self._gecis is not None:
            self._gecis.stop()
        self._gecis = QPropertyAnimation(sayfa, b"pos", self)
        self._gecis.setDuration(240)
        self._gecis.setStartValue(QPoint(28, 0))
        self._gecis.setEndValue(QPoint(0, 0))
        self._gecis.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._gecis.start()

    def rozetleri_guncelle(self):
        """Menüde onay bekleyen ayırtma ve okunmamış mesaj sayısını gösterir."""
        try:
            gelen = self.servis.gelen_talepler(usta_id=self.usta.id)
            bekleyen = sum(1 for t in gelen if al(t, "durum") == "BEKLIYOR")
            okunmamis = self.servis.okunmamis_mesaj_sayisi(usta_id=self.usta.id)
        except Exception:
            bekleyen = okunmamis = 0
        self.menu_dugmeleri["talepler"].rozet_yaz(bekleyen)
        self.menu_dugmeleri["mesajlar"].rozet_yaz(okunmamis)

    def bildir(self, mesaj):
        self.statusBar().showMessage("✓  " + mesaj, 6000)
        self.bildirim.goster(mesaj)
        self.rozetleri_guncelle()

    def usta_guncellendi(self):
        for usta in self.servis.usta_listele():
            if usta.id == self.usta.id:
                self.usta = usta
        self.kimligi_yaz()
        self.setWindowTitle(f"Sanayi Esnaf Sistemi — {al(self.usta, 'dukkan_adi')}")

    def dukkan_silindi(self):
        QTimer.singleShot(0, self.uyg.giris_goster)
