"""Program açılırken görünen intro (açılış) ekranı. Tıklanınca ya da Esc ile geçilebilir."""
import math

from PyQt6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QApplication, QWidget

from gui.cizim import disli_yolu, geri_esnek, logo_ciz, yumusat
from gui.stil import RENK

SURE = 3.6        # saniye
CIKIS = 0.45      # son kısımda pencere solar
MESAJLAR = [(0.00, "Motor çalıştırılıyor"), (0.30, "Veri tabanına bağlanılıyor"),
            (0.55, "Dükkânlar yükleniyor"), (0.80, "Sanayi açılıyor")]


class IntroPenceresi(QWidget):
    def __init__(self, bitince):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.SplashScreen)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("Sanayi Esnaf Sistemi")
        self.resize(820, 480)
        self.bitince = bitince
        self._bitti = False
        self._saat = QElapsedTimer()
        self._saat.start()
        self._zaman = QTimer(self)
        self._zaman.timeout.connect(self._tik)
        self._zaman.start(16)
        ekran = QApplication.primaryScreen()
        if ekran is not None:
            alan = ekran.availableGeometry()
            self.move(alan.center().x() - self.width() // 2, alan.center().y() - self.height() // 2)

    @property
    def t(self):
        return self._saat.elapsed() / 1000

    def _tik(self):
        t = self.t
        if t > SURE - CIKIS:
            self.setWindowOpacity(max(0.0, 1 - (t - (SURE - CIKIS)) / CIKIS))
        self.update()
        if t >= SURE:
            self.bitir()

    def bitir(self):
        if self._bitti:
            return
        self._bitti = True
        self._zaman.stop()
        self.close()
        self.bitince()

    def mousePressEvent(self, _olay):
        self.bitir()

    def keyPressEvent(self, olay):
        if olay.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.bitir()

    def paintEvent(self, _olay):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        t = self.t
        W, H = self.width(), self.height()
        kutu = QRectF(0, 0, W, H)

        # zemin: koyu, köşeleri yuvarlak, hafif ışık
        yol = QPainterPath()
        yol.addRoundedRect(kutu, 18, 18)
        p.setClipPath(yol)
        egim = QLinearGradient(0, 0, W, H)
        egim.setColorAt(0, QColor("#2A3940"))
        egim.setColorAt(1, QColor("#141C20"))
        p.fillRect(kutu, QBrush(egim))

        # arka planda dönen büyük dişliler
        aci = t * 0.35
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 12))
        p.drawPath(disli_yolu(QPointF(W - 40, H + 30), 230, 195, 18, aci, 90))
        p.setBrush(QColor(232, 103, 42, 26))
        p.drawPath(disli_yolu(QPointF(W - 330, H - 40), 95, 75, 10, -aci * 1.8 + 0.2, 32))
        p.setBrush(QColor(255, 255, 255, 9))
        p.drawPath(disli_yolu(QPointF(30, 10), 130, 108, 13, -aci * 1.4, 46))

        # süpürme ışığı (logo yerine oturunca bir kez geçer)
        if 0.9 < t < 2.0:
            x = (t - 0.9) / 1.1 * (W + 400) - 200
            isik = QLinearGradient(x - 120, 0, x + 120, 0)
            isik.setColorAt(0, QColor(255, 255, 255, 0))
            isik.setColorAt(0.5, QColor(255, 255, 255, 18))
            isik.setColorAt(1, QColor(255, 255, 255, 0))
            p.fillRect(kutu, QBrush(isik))

        # logo: dönerek büyür ve yerine oturur
        lt = min(1.0, t / 0.9)
        olcek = 0.2 + 0.8 * geri_esnek(lt)
        boyut = 120 * olcek
        merkez = QPointF(W / 2, H * 0.36)
        p.setOpacity(yumusat(t / 0.4))
        logo_ciz(p, QRectF(merkez.x() - boyut / 2, merkez.y() - boyut / 2, boyut, boyut),
                 aci=-math.pi * 1.5 * (1 - yumusat(lt)) + max(0, t - 0.9) * 0.6)
        p.setOpacity(1)

        # başlık harf harf belirir
        baslik = "SANAYİ ESNAF SİSTEMİ"
        p.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        olcu = p.fontMetrics()
        toplam = olcu.horizontalAdvance(baslik)
        x = W / 2 - toplam / 2
        y = H * 0.36 + 100
        for i, harf in enumerate(baslik):
            ht = (t - 0.75 - i * 0.035) / 0.35
            if ht > 0:
                e = yumusat(ht)
                p.setOpacity(e)
                p.setPen(QColor("white"))
                p.drawText(QPointF(x, y + 14 * (1 - e)), harf)
            x += olcu.horizontalAdvance(harf)
        p.setOpacity(1)

        # turuncu çizgi ve alt başlık
        ct = yumusat((t - 1.35) / 0.5)
        if ct > 0:
            p.fillRect(QRectF(W / 2 - 40 * ct, y + 18, 80 * ct, 3), QColor(RENK["vurgu"]))
            p.setOpacity(ct)
            p.setPen(QColor("#C9D1D4"))
            p.setFont(QFont("Segoe UI", 11))
            p.drawText(QRectF(0, y + 30, W, 26), Qt.AlignmentFlag.AlignHCenter,
                       "Sanayi sitesinin ortak deposu · stok · ayırtma · mesaj · hesap")
            p.setOpacity(1)

        # yükleme çubuğu ve durum yazısı
        ilerleme = yumusat(min(1.0, max(0.0, (t - 0.3) / (SURE - CIKIS - 0.5))))
        gen = 300
        cubuk = QRectF(W / 2 - gen / 2, H - 70, gen, 4)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 30))
        p.drawRoundedRect(cubuk, 2, 2)
        dolu = QRectF(cubuk)
        dolu.setWidth(gen * ilerleme)
        p.setBrush(QColor(RENK["vurgu"]))
        p.drawRoundedRect(dolu, 2, 2)
        mesaj = [m for esik, m in MESAJLAR if ilerleme >= esik][-1]
        p.setPen(QColor("#8C979C"))
        p.setFont(QFont("Segoe UI", 9))
        p.drawText(QRectF(0, H - 60, W, 22), Qt.AlignmentFlag.AlignHCenter,
                   f"{mesaj}{'.' * (int(t * 3) % 4)}")
        p.drawText(QRectF(24, H - 34, W - 48, 20), Qt.AlignmentFlag.AlignLeft,
                   "MBP 207 · Grup G35")
        p.drawText(QRectF(24, H - 34, W - 48, 20), Qt.AlignmentFlag.AlignRight,
                   "Geçmek için tıkla")

        # ince çerçeve
        p.setClipping(False)
        p.setPen(QPen(QColor(255, 255, 255, 25), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(kutu.adjusted(0.5, 0.5, -0.5, -0.5), 18, 18)
