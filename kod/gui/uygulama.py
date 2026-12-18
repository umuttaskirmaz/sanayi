"""Ana Tk penceresi: giriş ekranı ile çalışma ekranı arasında geçiş yapar."""
import tkinter as tk

from gui.tema import stil_kur
from gui.giris_ekrani import GirisEkrani
from gui.ana_ekran import AnaEkran


class Uygulama:
    def __init__(self, servis):
        self._dpi_ayarla()
        self.servis = servis
        self.aktif_usta = None
        self.kok = tk.Tk()
        self.kok.title("Sanayi Ağı — Usta Stok ve Parça Paylaşımı")
        self.kok.geometry("1200x740")
        self.kok.minsize(1020, 640)
        stil_kur(self.kok)
        self._ekran = None
        self.giris_goster()

    @staticmethod
    def _dpi_ayarla():
        try:  # Windows'ta bulanık yazıyı önler; diğer sistemlerde sessizce geçer
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError, ImportError):
            pass

    def _degistir(self, yeni_ekran):
        if self._ekran is not None:
            self._ekran.destroy()
        self._ekran = yeni_ekran
        self._ekran.pack(fill="both", expand=True)

    def giris_goster(self):
        self.aktif_usta = None
        self._degistir(GirisEkrani(self.kok, self))

    def ana_goster(self, usta):
        self.aktif_usta = usta
        self._degistir(AnaEkran(self.kok, self))

    def calistir(self):
        self.kok.mainloop()
