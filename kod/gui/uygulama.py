"""QApplication'ı kurar; giriş penceresi ile ana pencere arasında geçiş yapar."""
import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from gui.ana_pencere import AnaPencere
from gui.giris_penceresi import GirisPenceresi
from gui.stil import STIL


class Uygulama:
    def __init__(self, servis):
        self.qt = QApplication.instance() or QApplication(sys.argv)
        self.qt.setApplicationName("Sanayi Esnaf Sistemi")
        self.qt.setStyle("Fusion")  # her Windows sürümünde aynı görünsün, stil sayfasına uysun
        self.qt.setFont(QFont("Segoe UI", 10))
        self.qt.setStyleSheet(STIL)
        self.servis = servis
        self.pencere = None

    def _degistir(self, yeni):
        eski = self.pencere
        self.pencere = yeni
        yeni.show()
        if eski is not None:
            eski.close()
            eski.deleteLater()

    def giris_goster(self):
        self._degistir(GirisPenceresi(self))

    def ana_goster(self, usta):
        self._degistir(AnaPencere(self, usta))

    def calistir(self):
        self.giris_goster()
        return self.qt.exec()
