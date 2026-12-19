"""QApplication'ı kurar; intro → giriş penceresi → (motor animasyonu) → ana pencere geçişlerini yapar."""
import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from gui.ana_pencere import AnaPencere
from gui.cizim import uygulama_ikonu
from gui.giris_penceresi import GirisPenceresi
from gui.intro import IntroPenceresi
from gui.stil import STIL


class Uygulama:
    def __init__(self, servis, animasyonlu=True):
        self.qt = QApplication.instance() or QApplication(sys.argv)
        self.qt.setApplicationName("Sanayi Esnaf Sistemi")
        self.qt.setStyle("Fusion")  # her Windows sürümünde aynı görünsün, stil sayfasına uysun
        self.qt.setFont(QFont("Segoe UI", 10))
        self.qt.setStyleSheet(STIL)
        self.qt.setWindowIcon(uygulama_ikonu())
        self.servis = servis
        self.animasyonlu = animasyonlu
        self.pencere = None
        self._intro = None

    def _degistir(self, yeni, eski_boyut=False):
        eski = self.pencere
        self.pencere = yeni
        if eski is not None and eski_boyut and not eski.isMaximized():
            yeni.setGeometry(eski.geometry())
        if eski is not None and eski.isMaximized():
            yeni.showMaximized()
        else:
            yeni.show()
        if eski is not None:
            eski.close()
            eski.deleteLater()

    def giris_goster(self):
        self._degistir(GirisPenceresi(self), eski_boyut=True)

    def ana_goster(self, usta):
        self._degistir(AnaPencere(self, usta), eski_boyut=True)

    def calistir(self):
        if self.animasyonlu:
            self._intro = IntroPenceresi(self.giris_goster)
            self._intro.show()
        else:
            self.giris_goster()
        return self.qt.exec()
