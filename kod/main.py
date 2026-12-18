"""Sanayi Esnaf Sistemi — giriş noktası. PyCharm'da bu dosyayı çalıştırın."""
import os
import sys

from veritabani import VeriTabani
from servis import SanayiServisi
from gui.uygulama import Uygulama

# sanayi.db her zaman main.py ile aynı klasörde oluşur (hangi klasörden çalıştırılırsa çalıştırılsın)
DB_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sanayi.db")


def main():
    vt = VeriTabani(DB_YOLU)
    servis = SanayiServisi(vt)
    sonuc = Uygulama(servis).calistir()
    vt.kapat()
    sys.exit(sonuc)


if __name__ == "__main__":
    main()
