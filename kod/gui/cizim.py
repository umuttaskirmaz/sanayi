"""QPainter ile çizilen görseller: logo, menü ikonları, dişli ve motor animasyonu.
Resim dosyası kullanılmaz; her şey koddan çizildiği için her bilgisayarda aynı görünür."""
import math

from PyQt6.QtCore import QElapsedTimer, QPointF, QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import (QBrush, QColor, QFont, QIcon, QLinearGradient, QPainter, QPainterPath,
                         QPen, QPixmap, QRadialGradient)
from PyQt6.QtWidgets import QWidget

from gui.stil import RENK


# ---------------------------------------------------------------- yardımcı şekiller
def disli_yolu(merkez, r_dis, r_ic, dis_sayisi, aci=0.0, delik=0.0, altigen_delik=False):
    """Dişli çark şekli. aci radyan. delik > 0 ise ortası boş (altıgen ya da yuvarlak)."""
    yol = QPainterPath()
    adim = 2 * math.pi / dis_sayisi
    kok, uc = adim * 0.30, adim * 0.19
    for i in range(dis_sayisi):
        a = aci + i * adim
        noktalar = [(r_ic, a - kok), (r_dis, a - uc), (r_dis, a + uc), (r_ic, a + kok)]
        for j, (r, t) in enumerate(noktalar):
            p = QPointF(merkez.x() + r * math.cos(t), merkez.y() + r * math.sin(t))
            if i == 0 and j == 0:
                yol.moveTo(p)
            else:
                yol.lineTo(p)
        # iki diş arasındaki dip kısmı yay gibi
        a2 = a + kok
        for k in range(1, 4):
            t = a2 + (adim - 2 * kok) * k / 4
            yol.lineTo(QPointF(merkez.x() + r_ic * math.cos(t), merkez.y() + r_ic * math.sin(t)))
    yol.closeSubpath()
    if delik:
        if altigen_delik:
            ic = QPainterPath()
            for k in range(6):
                t = aci + math.pi / 6 + k * math.pi / 3
                p = QPointF(merkez.x() + delik * math.cos(t), merkez.y() + delik * math.sin(t))
                ic.moveTo(p) if k == 0 else ic.lineTo(p)
            ic.closeSubpath()
        else:
            ic = QPainterPath()
            ic.addEllipse(merkez, delik, delik)
        yol = yol.subtracted(ic)
    return yol


def yumusat(t):
    """0..1 arasını yavaş başlayıp yavaş biten eğriye çevirir."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def geri_esnek(t):
    """Hafifçe hedefi aşıp yerine oturan eğri (logo girişinde)."""
    t = max(0.0, min(1.0, t))
    s = 1.70158
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


# ---------------------------------------------------------------- logo
def logo_ciz(p, kutu, aci=0.0):
    """Turuncu yuvarlak kare içinde beyaz dişli; dişlinin ortasında somun (altıgen) deliği."""
    s = kutu.width()
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    egim = QLinearGradient(kutu.topLeft(), kutu.bottomRight())
    egim.setColorAt(0, QColor("#F5893F"))
    egim.setColorAt(1, QColor("#D4501A"))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(egim))
    p.drawRoundedRect(kutu, s * 0.26, s * 0.26)
    # üstte ince parlaklık
    parlak = QLinearGradient(kutu.topLeft(), QPointF(kutu.left(), kutu.center().y()))
    parlak.setColorAt(0, QColor(255, 255, 255, 60))
    parlak.setColorAt(1, QColor(255, 255, 255, 0))
    p.setBrush(QBrush(parlak))
    p.drawRoundedRect(kutu, s * 0.26, s * 0.26)

    merkez = kutu.center()
    golge = disli_yolu(merkez + QPointF(0, s * 0.025), s * 0.36, s * 0.27, 9, aci, s * 0.12, True)
    p.setBrush(QColor(120, 40, 0, 70))
    p.drawPath(golge)
    p.setBrush(QColor("white"))
    p.drawPath(disli_yolu(merkez, s * 0.36, s * 0.27, 9, aci, s * 0.12, True))
    # dişli gövdesindeki halka çizgisi
    p.setPen(QPen(QColor(232, 103, 42, 90), max(1.0, s * 0.02)))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawEllipse(merkez, s * 0.2, s * 0.2)
    p.restore()


def logo_pixmap(boyut=64):
    pm = QPixmap(boyut * 2, boyut * 2)
    pm.setDevicePixelRatio(2)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    logo_ciz(p, QRectF(0, 0, boyut, boyut))
    p.end()
    return pm


def uygulama_ikonu():
    ikon = QIcon()
    for b in (16, 24, 32, 48, 64, 128, 256):
        ikon.addPixmap(logo_pixmap(b))
    return ikon


class Logo(QWidget):
    """Sabit boyutlu logo. donsun=True ise dişli yavaşça döner."""

    def __init__(self, boyut=40, donsun=False):
        super().__init__()
        self.setFixedSize(boyut, boyut)
        self.aci = 0.0
        if donsun:
            self._zaman = QTimer(self)
            self._zaman.timeout.connect(self._dondur)
            self._zaman.start(33)

    def _dondur(self):
        self.aci += 0.012
        self.update()

    def paintEvent(self, _olay):
        p = QPainter(self)
        logo_ciz(p, QRectF(0, 0, self.width(), self.height()), self.aci)


# ---------------------------------------------------------------- ikonlar
def ikon_ciz(p, ad, kutu, renk):
    """24x24'lük bir ızgaraya göre çizilen çizgi ikonlar."""
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.translate(kutu.topLeft())
    p.scale(kutu.width() / 24, kutu.height() / 24)
    kalem = QPen(QColor(renk), 1.9, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                 Qt.PenJoinStyle.RoundJoin)
    p.setPen(kalem)
    p.setBrush(Qt.BrushStyle.NoBrush)
    R = QRectF
    if ad == "panel":
        for x, y, w, h in ((3, 3, 8, 10), (13, 3, 8, 6), (13, 11, 8, 10), (3, 15, 8, 6)):
            p.drawRoundedRect(R(x, y, w, h), 1.8, 1.8)
    elif ad == "stok":
        yol = QPainterPath()
        yol.moveTo(12, 2.5); yol.lineTo(20.5, 7); yol.lineTo(20.5, 17); yol.lineTo(12, 21.5)
        yol.lineTo(3.5, 17); yol.lineTo(3.5, 7); yol.closeSubpath()
        p.drawPath(yol)
        p.drawPolyline([QPointF(3.5, 7), QPointF(12, 11.5), QPointF(20.5, 7)])
        p.drawLine(QPointF(12, 11.5), QPointF(12, 21.5))
    elif ad == "ara":
        p.drawEllipse(R(3.5, 3.5, 12, 12))
        p.drawLine(QPointF(14, 14), QPointF(20.5, 20.5))
    elif ad == "ayirt":
        p.drawLine(QPointF(4, 8), QPointF(19, 8)); p.drawPolyline([QPointF(15, 4), QPointF(19, 8), QPointF(15, 12)])
        p.drawLine(QPointF(20, 16), QPointF(5, 16)); p.drawPolyline([QPointF(9, 12), QPointF(5, 16), QPointF(9, 20)])
    elif ad == "mesaj":
        yol = QPainterPath()
        yol.addRoundedRect(R(3, 4, 18, 13), 3.5, 3.5)
        p.drawPath(yol)
        p.drawPolyline([QPointF(8, 17), QPointF(7, 21), QPointF(12, 17)])
        for x in (8, 12, 16):
            p.drawPoint(QPointF(x, 10.5))
    elif ad == "hesap":
        p.drawRoundedRect(R(3, 6, 18, 14), 2.5, 2.5)
        p.drawLine(QPointF(5, 6), QPointF(16, 3))
        p.drawRoundedRect(R(14.5, 11, 6.5, 4.5), 1.5, 1.5)
    elif ad == "pano":
        p.drawRoundedRect(R(4.5, 4.5, 15, 17), 2.2, 2.2)
        p.drawRoundedRect(R(8.5, 2.5, 7, 4), 1.2, 1.2)
        for y in (11, 14.5, 18):
            p.drawLine(QPointF(8, y), QPointF(16, y))
    elif ad == "rehber":
        p.drawEllipse(R(5.5, 4, 6, 6)); p.drawArc(R(2.5, 12, 12, 12), 0, 180 * 16)
        p.drawEllipse(R(14, 5.5, 4.5, 4.5)); p.drawArc(R(13, 13, 9, 9), 0, 180 * 16)
    elif ad == "cikis":
        p.drawArc(R(4, 5, 16, 16), 125 * 16, 290 * 16)
        p.drawLine(QPointF(12, 2.5), QPointF(12, 11))
    elif ad == "buyut":
        for a, b, c in (((4, 9), (4, 4), (9, 4)), ((15, 4), (20, 4), (20, 9)),
                        ((20, 15), (20, 20), (15, 20)), ((9, 20), (4, 20), (4, 15))):
            p.drawPolyline([QPointF(*a), QPointF(*b), QPointF(*c)])
    elif ad == "arti":
        p.drawLine(QPointF(12, 5), QPointF(12, 19)); p.drawLine(QPointF(5, 12), QPointF(19, 12))
    elif ad == "onay":
        p.drawPolyline([QPointF(4.5, 12.5), QPointF(9.5, 17.5), QPointF(19.5, 6.5)])
    elif ad == "red":
        p.drawLine(QPointF(6, 6), QPointF(18, 18)); p.drawLine(QPointF(18, 6), QPointF(6, 18))
    elif ad == "iade":
        p.drawArc(R(5, 6, 15, 13), -90 * 16, 230 * 16)
        p.drawPolyline([QPointF(8, 3.5), QPointF(4.5, 7.5), QPointF(8.5, 11)])
    elif ad == "kalem":
        yol = QPainterPath()
        yol.moveTo(15.5, 4.5); yol.lineTo(19.5, 8.5); yol.lineTo(8.5, 19.5); yol.lineTo(4, 20)
        yol.lineTo(4.5, 15.5); yol.closeSubpath()
        p.drawPath(yol)
    elif ad == "cop":
        p.drawLine(QPointF(4, 6.5), QPointF(20, 6.5))
        p.drawPolyline([QPointF(9, 6.5), QPointF(9.5, 3.5), QPointF(14.5, 3.5), QPointF(15, 6.5)])
        p.drawPolyline([QPointF(6, 6.5), QPointF(7, 20.5), QPointF(17, 20.5), QPointF(18, 6.5)])
    elif ad == "lira":
        p.drawLine(QPointF(9.5, 3), QPointF(9.5, 20))
        p.drawLine(QPointF(6, 11), QPointF(14, 8)); p.drawLine(QPointF(6, 15), QPointF(14, 12))
        p.drawArc(R(1.5, 8, 18, 12), -90 * 16, 120 * 16)
    elif ad == "uyari":
        yol = QPainterPath()
        yol.moveTo(12, 3.5); yol.lineTo(21, 20); yol.lineTo(3, 20); yol.closeSubpath()
        p.drawPath(yol)
        p.drawLine(QPointF(12, 9.5), QPointF(12, 14)); p.drawPoint(QPointF(12, 17))
    elif ad == "parca":
        p.drawPath(disli_yolu(QPointF(12, 12), 9.5, 7, 8, 0, 3))
    p.restore()


def ikon(ad, renk=None, boyut=20):
    renk = renk or RENK["yazi"]
    pm = QPixmap(boyut * 2, boyut * 2)
    pm.setDevicePixelRatio(2)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    ikon_ciz(p, ad, QRectF(0, 0, boyut, boyut), renk)
    p.end()
    return QIcon(pm)


# ---------------------------------------------------------------- motor animasyonu
class MotorCizici:
    """Pistonlu, dişlili küçük bir motor çizer. aci: krank açısı (radyan)."""

    @staticmethod
    def ciz(p, merkez, olcek, aci, ana_renk=None, ikinci_renk=None, koyu_zemin=True):
        ana_renk = QColor(ana_renk or RENK["vurgu"])
        ikinci_renk = QColor(ikinci_renk or ("#C9D1D4" if koyu_zemin else "#9AA3A7"))
        metal = QColor("#E9ECEE" if koyu_zemin else "#5B666B")
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = merkez.x(), merkez.y()
        R1, n1 = 62 * olcek, 14
        R2, n2 = 36 * olcek, 8
        dis = 9 * olcek
        # ikinci dişli sağ altta, birinciyle kavrayacak şekilde
        uzaklik = (R1 - dis * 0.5) + (R2 - dis * 0.5) - 1 * olcek
        aci2_yon = math.radians(28)
        c2 = QPointF(cx + uzaklik * math.cos(aci2_yon), cy + uzaklik * math.sin(aci2_yon))
        a2 = aci2_yon + math.pi + math.pi / n2 - (aci - aci2_yon) * n1 / n2

        # silindir (pistonun gömleği)
        krank = 24 * olcek
        biyel = 104 * olcek
        sil_gen = 46 * olcek
        sil_ust = cy - krank - biyel - 34 * olcek
        sil_alt = cy - R1 + 10 * olcek
        p.setPen(QPen(metal, 2.2 * olcek))
        p.setBrush(QColor(255, 255, 255, 18 if koyu_zemin else 30))
        p.drawRoundedRect(QRectF(cx - sil_gen / 2 - 5 * olcek, sil_ust, sil_gen + 10 * olcek,
                                 sil_alt - sil_ust), 6 * olcek, 6 * olcek)
        # soğutma kanatçıkları
        for k in range(4):
            y = sil_ust + 10 * olcek + k * 11 * olcek
            p.drawLine(QPointF(cx - sil_gen / 2 - 14 * olcek, y), QPointF(cx - sil_gen / 2 - 5 * olcek, y))
            p.drawLine(QPointF(cx + sil_gen / 2 + 5 * olcek, y), QPointF(cx + sil_gen / 2 + 14 * olcek, y))

        # krank pimi, biyel ve piston
        pim = QPointF(cx + krank * math.cos(aci), cy + krank * math.sin(aci))
        dy = math.sqrt(max(biyel ** 2 - (pim.x() - cx) ** 2, 0))
        piston_pim = QPointF(cx, pim.y() - dy)
        pist_y = piston_pim.y() - 16 * olcek
        # yanma ışığı: piston en üstteyken parlar
        isik = max(0.0, -math.sin(aci))
        if isik > 0.85:
            kuv = (isik - 0.85) / 0.15
            g = QRadialGradient(QPointF(cx, sil_ust + 8 * olcek), 34 * olcek)
            g.setColorAt(0, QColor(255, 190, 90, int(200 * kuv)))
            g.setColorAt(1, QColor(255, 120, 40, 0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(g))
            p.drawEllipse(QPointF(cx, sil_ust + 8 * olcek), 34 * olcek, 34 * olcek)

        # dişliler
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(ikinci_renk)
        p.drawPath(disli_yolu(c2, R2, R2 - dis, n2, a2, 10 * olcek))
        p.setBrush(ana_renk)
        p.drawPath(disli_yolu(merkez, R1, R1 - dis, n1, aci, 0))
        # büyük dişlinin göbeği ve kolları
        p.setBrush(QColor(0, 0, 0, 55))
        for k in range(5):
            t = aci + k * 2 * math.pi / 5 + math.pi / 5
            p.drawEllipse(QPointF(cx + 33 * olcek * math.cos(t), cy + 33 * olcek * math.sin(t)),
                          9 * olcek, 9 * olcek)
        p.setBrush(QColor(255, 255, 255, 230))
        p.drawEllipse(merkez, 10 * olcek, 10 * olcek)

        # biyel kolu
        p.setPen(QPen(metal, 7 * olcek, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(pim, piston_pim)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(metal)
        p.drawEllipse(pim, 6 * olcek, 6 * olcek)
        # piston
        p.setBrush(QColor("#F4F5F6") if koyu_zemin else QColor("#46525A"))
        p.drawRoundedRect(QRectF(cx - sil_gen / 2, pist_y, sil_gen, 28 * olcek), 4 * olcek, 4 * olcek)
        p.setPen(QPen(QColor(0, 0, 0, 60), 1.4 * olcek))
        for k in range(2):
            y = pist_y + 6 * olcek + k * 5 * olcek
            p.drawLine(QPointF(cx - sil_gen / 2 + 3 * olcek, y), QPointF(cx + sil_gen / 2 - 3 * olcek, y))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(ana_renk)
        p.drawEllipse(piston_pim, 4.5 * olcek, 4.5 * olcek)
        p.restore()


class YuklemeKatmani(QWidget):
    """Bir pencerenin üstünü kaplayan, dönen motorlu 'hazırlanıyor' ekranı.
    sure_ms sonunda bitince() çağrılır."""

    ADIMLAR = ["Dükkân bilgileri okunuyor", "Stok sayılıyor", "Ayırtmalar kontrol ediliyor",
               "Mesajlar getiriliyor", "Hesaplar hesaplanıyor"]

    def __init__(self, ebeveyn, baslik, bitince, sure_ms=2200):
        super().__init__(ebeveyn)
        self.baslik = baslik
        self.bitince = bitince
        self.sure = sure_ms / 1000
        self._saat = QElapsedTimer()
        self._saat.start()
        self._bitti = False
        self.setGeometry(ebeveyn.rect())
        self._zaman = QTimer(self)
        self._zaman.timeout.connect(self._tik)
        self._zaman.start(16)
        self.show()
        self.raise_()

    @property
    def gecen(self):
        return self._saat.elapsed() / 1000

    def _tik(self):
        if self.parentWidget() is not None:
            self.setGeometry(self.parentWidget().rect())
        self.update()
        if self.gecen >= self.sure and not self._bitti:
            self._bitti = True
            self._zaman.stop()
            self.bitince()

    def mousePressEvent(self, _olay):
        pass  # alttaki pencereye tıklanmasın

    def paintEvent(self, _olay):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = self.gecen
        giris = yumusat(t / 0.35)
        W, H = self.width(), self.height()
        p.fillRect(self.rect(), QColor(23, 32, 37, int(242 * giris)))

        olcek = min(W, H) / 560
        merkez = QPointF(W / 2, H / 2 + 50 * olcek)
        hiz = 7.5 * min(1.0, t / 0.6)  # motor yavaşça devir alır
        aci = t * hiz + 0.5 * t * t
        p.setOpacity(giris)
        MotorCizici.ciz(p, merkez, olcek * 1.15, aci)

        p.setPen(QColor("white"))
        p.setFont(QFont("Segoe UI", max(12, int(17 * olcek)), QFont.Weight.Bold))
        yazi_y = merkez.y() + 92 * olcek
        p.drawText(QRectF(0, yazi_y, W, 40 * olcek), Qt.AlignmentFlag.AlignHCenter, self.baslik)
        ilerleme = min(1.0, t / self.sure)
        adim = self.ADIMLAR[min(int(ilerleme * len(self.ADIMLAR)), len(self.ADIMLAR) - 1)]
        noktalar = "." * (int(t * 3) % 4)
        p.setPen(QColor("#C9D1D4"))
        p.setFont(QFont("Segoe UI", max(9, int(10.5 * olcek))))
        p.drawText(QRectF(0, yazi_y + 40 * olcek, W, 30 * olcek), Qt.AlignmentFlag.AlignHCenter,
                   adim + noktalar)
        # ilerleme çubuğu
        gen = 260 * olcek
        cubuk = QRectF(W / 2 - gen / 2, yazi_y + 80 * olcek, gen, 5 * olcek)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 40))
        p.drawRoundedRect(cubuk, 2.5 * olcek, 2.5 * olcek)
        dolu = QRectF(cubuk)
        dolu.setWidth(gen * yumusat(ilerleme))
        p.setBrush(QColor(RENK["vurgu"]))
        p.drawRoundedRect(dolu, 2.5 * olcek, 2.5 * olcek)


class DisliZemin(QWidget):
    """Arka planda yavaşça dönen soluk dişliler (giriş ekranının sol paneli için)."""

    def __init__(self, zemin_rengi):
        super().__init__()
        self.zemin = QColor(zemin_rengi)
        self.aci = 0.0
        self._zaman = QTimer(self)
        self._zaman.timeout.connect(self._tik)
        self._zaman.start(40)

    def _tik(self):
        self.aci += 0.006
        self.update()

    def paintEvent(self, _olay):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        egim = QLinearGradient(0, 0, 0, self.height())
        egim.setColorAt(0, self.zemin.lighter(118))
        egim.setColorAt(1, self.zemin)
        p.fillRect(self.rect(), QBrush(egim))
        W, H = self.width(), self.height()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 13))
        p.drawPath(disli_yolu(QPointF(W * 0.92, H * 0.93), 190, 160, 16, self.aci, 70))
        p.setBrush(QColor(232, 103, 42, 30))
        b = QPointF(W * 0.92 - 252, H * 0.93 - 76)
        p.drawPath(disli_yolu(b, 80, 62, 9, -self.aci * 16 / 9 + 0.18, 26))
        p.setBrush(QColor(255, 255, 255, 10))
        p.drawPath(disli_yolu(QPointF(W * 0.05, H * 0.04), 110, 90, 11, -self.aci * 1.3, 38))
