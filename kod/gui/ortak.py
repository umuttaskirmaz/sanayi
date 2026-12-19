"""Arayüzün ortak parçaları: kayıttan alan okuma, güvenli çağrı, tablo, kart, form penceresi."""
import sqlite3

from PyQt6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QRectF, QSize, Qt, QTimer, QVariantAnimation
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import (QAbstractItemView, QAbstractSpinBox, QComboBox, QDialog, QDoubleSpinBox, QFrame,
                             QGraphicsDropShadowEffect, QGraphicsOpacityEffect, QGridLayout, QHBoxLayout,
                             QHeaderView, QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton,
                             QSpinBox, QStyle, QStyledItemDelegate, QStyleOptionViewItem, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

from gui.cizim import Logo, ikon
from gui.stil import RENK

TUR_ETIKET = {"ODUNC": "Ödünç", "SATIS": "Satın alma"}
DURUM_ETIKET = {"BEKLIYOR": "Bekliyor", "ONAYLANDI": "Onaylandı",
                "REDDEDILDI": "Reddedildi", "IADE_EDILDI": "İade edildi"}
DURUM_RENK = {"BEKLIYOR": RENK["uyari"], "ONAYLANDI": RENK["iyi"],
              "REDDEDILDI": RENK["soluk"], "IADE_EDILDI": RENK["soluk"]}


def al(kayit, alan, varsayilan=""):
    """Servisten gelen kayıt nesne, sözlük ya da sqlite3.Row olabilir; üçünü de okur."""
    if kayit is None:
        return varsayilan
    if isinstance(kayit, dict):
        deger = kayit.get(alan, varsayilan)
    else:
        deger = getattr(kayit, alan, None)
        if deger is None:
            try:
                deger = kayit[alan]
            except (KeyError, IndexError, TypeError):
                deger = varsayilan
    return varsayilan if deger is None else deger


def para(deger, isaretli=False):
    try:
        sayi = float(deger)
    except (TypeError, ValueError):
        return "-"
    metin = f"{abs(sayi) if isaretli else sayi:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if isaretli:
        metin = ("+" if sayi > 0 else "−" if sayi < 0 else "") + metin
    return metin + " ₺"


def guvenli(ebeveyn, servis_metodu, /, **kwargs):
    """Servis metodunu çağırır, hata olursa anlamlı mesaj gösterir. Dönüş: (başarılı_mı, sonuç)"""
    try:
        return True, servis_metodu(**kwargs)
    except ValueError as hata:
        QMessageBox.warning(ebeveyn, "İşlem yapılamadı", str(hata))
    except sqlite3.IntegrityError as hata:
        QMessageBox.critical(ebeveyn, "Kayıt çakışması", f"Veri tabanı bu kaydı kabul etmedi.\n\n{hata}")
    except sqlite3.Error as hata:
        QMessageBox.critical(ebeveyn, "Veri tabanı hatası", str(hata))
    except Exception as hata:  # beklenmeyen her şey: uygulama çökmesin
        QMessageBox.critical(ebeveyn, "Beklenmeyen hata", f"{type(hata).__name__}: {hata}")
    return False, None


def onayla(ebeveyn, baslik, mesaj):
    cevap = QMessageBox.question(ebeveyn, baslik, mesaj,
                                 QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                 QMessageBox.StandardButton.No)
    return cevap == QMessageBox.StandardButton.Yes


def bilgi(ebeveyn, baslik, mesaj):
    QMessageBox.information(ebeveyn, baslik, mesaj)


IKON_RENGI = {"vurgu": "white", "tehlike": RENK["kotu"], None: RENK["yazi"]}


def dugme(metin, tur=None, tiklaninca=None, ikon_adi=None):
    btn = QPushButton(metin)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    if tur:
        btn.setProperty("tur", tur)
    if ikon_adi:
        btn.setIcon(ikon(ikon_adi, IKON_RENGI.get(tur, RENK["yazi"]), 16))
        btn.setIconSize(QSize(16, 16))
    if tiklaninca:
        btn.clicked.connect(tiklaninca)
    return btn


def dugme_satiri(*dugmeler, sag=False):
    satir = QHBoxLayout()
    satir.setSpacing(8)
    if sag:
        satir.addStretch()
    for btn in dugmeler:
        satir.addWidget(btn)
    if not sag:
        satir.addStretch()
    return satir


def etiket(metin, ad=None):
    lbl = QLabel(metin)
    if ad:
        lbl.setObjectName(ad)
    return lbl


def logo(boyut=34, donsun=False):
    """Koddan çizilen dişli logo (gui/cizim.py)."""
    return Logo(boyut, donsun)


def golge_ver(widget, bulaniklik=22, y=3, saydamlik=26):
    efekt = QGraphicsDropShadowEffect(widget)
    efekt.setBlurRadius(bulaniklik)
    efekt.setOffset(0, y)
    efekt.setColor(QColor(31, 42, 48, saydamlik))
    widget.setGraphicsEffect(efekt)


class Kart(QFrame):
    """Beyaz, yuvarlak köşeli kutu. icerik: QVBoxLayout"""

    def __init__(self, bosluk=16):
        super().__init__()
        self.setObjectName("kart")
        self.icerik = QVBoxLayout(self)
        self.icerik.setContentsMargins(bosluk, bosluk, bosluk, bosluk)
        self.icerik.setSpacing(10)


class StatKart(Kart):
    """Özet kartı: renkli üst şerit, başlık, büyük sayı ve sağda ikon. say() sayıyı sayarak yazar."""

    def __init__(self, baslik, renk, ikon_adi=None):
        super().__init__(bosluk=0)
        serit = QFrame()
        serit.setFixedHeight(4)
        serit.setStyleSheet(f"background:{renk}; border-top-left-radius:10px; border-top-right-radius:10px;")
        self.icerik.addWidget(serit)
        satir = QHBoxLayout()
        satir.setContentsMargins(16, 10, 14, 14)
        ic = QVBoxLayout()
        ic.setSpacing(2)
        ic.addWidget(etiket(baslik.upper(), "statEtiket"))
        self.sayi = QLabel("–")
        self.sayi.setStyleSheet(f"font-size:18pt; font-weight:bold; color:{renk};")
        ic.addWidget(self.sayi)
        satir.addLayout(ic, 1)
        if ikon_adi:
            yuvarlak = QLabel()
            yuvarlak.setFixedSize(38, 38)
            yuvarlak.setAlignment(Qt.AlignmentFlag.AlignCenter)
            renk_q = QColor(renk)
            yuvarlak.setStyleSheet(f"background: rgba({renk_q.red()},{renk_q.green()},{renk_q.blue()},28);"
                                   "border-radius: 19px;")
            yuvarlak.setPixmap(ikon(ikon_adi, renk, 20).pixmap(20, 20))
            satir.addWidget(yuvarlak, 0, Qt.AlignmentFlag.AlignTop)
        self.icerik.addLayout(satir)
        golge_ver(self)
        self._deger = 0.0
        self._animasyon = None

    def yaz(self, metin):
        self.sayi.setText(str(metin))

    def say(self, deger, bicim=lambda v: str(int(round(v)))):
        """Eski değerden yenisine kısa bir sayma animasyonuyla geçer."""
        deger = float(deger or 0)
        if self._animasyon is not None:
            self._animasyon.stop()
        self._animasyon = QVariantAnimation(self)
        self._animasyon.setStartValue(self._deger)
        self._animasyon.setEndValue(deger)
        self._animasyon.setDuration(650)
        self._animasyon.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animasyon.valueChanged.connect(lambda v: self.sayi.setText(bicim(v)))
        self._animasyon.start()
        self.sayi.setText(bicim(self._deger))
        self._deger = deger


class RozetDelegesi(QStyledItemDelegate):
    """Durum kolonlarını renkli hap (rozet) olarak çizer; renk hücrenin yazı renginden alınır."""

    def paint(self, cizer, secenek, indeks):
        opt = QStyleOptionViewItem(secenek)
        self.initStyleOption(opt, indeks)
        metin = opt.text
        opt.text = ""
        stil = opt.widget.style() if opt.widget else None
        if stil:
            stil.drawControl(QStyle.ControlElement.CE_ItemViewItem, opt, cizer, opt.widget)
        if not metin:
            return
        firca = indeks.data(Qt.ItemDataRole.ForegroundRole)
        renk = firca.color() if firca is not None else QColor(RENK["soluk"])
        cizer.save()
        cizer.setRenderHint(QPainter.RenderHint.Antialiasing)
        yazi = opt.font
        yazi.setPointSizeF(8.6)
        yazi.setBold(True)
        cizer.setFont(yazi)
        genislik = cizer.fontMetrics().horizontalAdvance(metin) + 20
        kutu = QRectF(opt.rect.left() + 6, opt.rect.center().y() - 10.5, genislik, 21)
        zemin = QColor(renk)
        zemin.setAlpha(30)
        cizer.setPen(Qt.PenStyle.NoPen)
        cizer.setBrush(zemin)
        cizer.drawRoundedRect(kutu, 10.5, 10.5)
        cizer.setPen(renk)
        cizer.drawText(kutu, Qt.AlignmentFlag.AlignCenter, metin)
        cizer.restore()


class _SiraliItem(QTableWidgetItem):
    """Sayısal kolonlar yazı gibi değil, sayı gibi sıralansın."""

    def __lt__(self, diger):
        a = self.data(Qt.ItemDataRole.UserRole + 1)
        b = diger.data(Qt.ItemDataRole.UserRole + 1)
        if a is not None and b is not None:
            return a < b
        return super().__lt__(diger)


class Tablo(QTableWidget):
    """kolonlar: [(başlık, genişlik, hizalama[, 'rozet']), ...]  genişlik 0 ise kolon esner.
    hizalama: 'sol', 'orta', 'sag'.  Dördüncü eleman 'rozet' ise kolon renkli hap olarak çizilir.
    Sığmayan yazıların tamamı fareyle üstüne gelince ipucu (tooltip) olarak görünür."""

    HIZA = {"sol": Qt.AlignmentFlag.AlignLeft, "orta": Qt.AlignmentFlag.AlignHCenter,
            "sag": Qt.AlignmentFlag.AlignRight}

    def __init__(self, kolonlar):
        super().__init__(0, len(kolonlar))
        self._kolonlar = kolonlar
        self._kayitlar = []
        self.setHorizontalHeaderLabels([k[0] for k in kolonlar])
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(32)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.setShowGrid(False)
        self.setWordWrap(False)
        baslik = self.horizontalHeader()
        baslik.setHighlightSections(False)
        baslik.setSortIndicator(-1, Qt.SortOrder.AscendingOrder)  # başlığa tıklanana kadar servisin sırası korunur
        self._rozet = RozetDelegesi(self)
        for sira, kolon in enumerate(kolonlar):
            genislik = kolon[1]
            if len(kolon) > 3 and kolon[3] == "rozet":
                self.setItemDelegateForColumn(sira, self._rozet)
            baslik_hucre = QTableWidgetItem(kolon[0])
            baslik_hucre.setTextAlignment(self.HIZA[kolon[2]] | Qt.AlignmentFlag.AlignVCenter)
            self.setHorizontalHeaderItem(sira, baslik_hucre)
            if genislik:
                baslik.setSectionResizeMode(sira, QHeaderView.ResizeMode.Interactive)
                self.setColumnWidth(sira, genislik)
            else:
                baslik.setSectionResizeMode(sira, QHeaderView.ResizeMode.Stretch)
        self._bos = QLabel(self.viewport())
        self._bos.setObjectName("soluk")
        self._bos.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._bos.hide()

    def doldur(self, kayitlar, degerler, renk=None, bos_mesaj="Gösterilecek kayıt yok."):
        """degerler(kayit) -> her kolon için değer; değer (gösterim, sıralama_anahtarı) olabilir.
        renk(kayit) -> o satırın yazı rengi (ya da None)."""
        self.setSortingEnabled(False)
        self.setRowCount(0)
        self._kayitlar = list(kayitlar or [])
        for sira, kayit in enumerate(self._kayitlar):
            self.insertRow(sira)
            satir_rengi = renk(kayit) if renk else None
            for kolon, deger in enumerate(degerler(kayit)):
                if isinstance(deger, tuple):
                    gosterim, anahtar = deger
                else:
                    gosterim = deger
                    anahtar = deger if isinstance(deger, (int, float)) else None
                yazi = "" if gosterim is None else str(gosterim)
                hucre = _SiraliItem(yazi)
                if len(yazi) > 14:
                    hucre.setToolTip(yazi)
                if anahtar is not None:
                    hucre.setData(Qt.ItemDataRole.UserRole + 1, anahtar)
                hucre.setTextAlignment(self.HIZA[self._kolonlar[kolon][2]] | Qt.AlignmentFlag.AlignVCenter)
                if kolon == 0:
                    hucre.setData(Qt.ItemDataRole.UserRole, sira)
                hucre.setForeground(QColor(satir_rengi or RENK["yazi"]))
                self.setItem(sira, kolon, hucre)
        self.setSortingEnabled(True)
        self._bos.setText(bos_mesaj)
        self._bos.setVisible(not self._kayitlar)
        self._bos_konumla()

    def secili(self):
        satirlar = self.selectionModel().selectedRows()
        if not satirlar:
            return None
        hucre = self.item(satirlar[0].row(), 0)
        return self._kayitlar[hucre.data(Qt.ItemDataRole.UserRole)]

    def kayit_sec(self, kosul):
        """kosul(kayit) doğru olan ilk satırı seçer; bulursa True döner."""
        for satir in range(self.rowCount()):
            kayit = self._kayitlar[self.item(satir, 0).data(Qt.ItemDataRole.UserRole)]
            if kosul(kayit):
                self.selectRow(satir)
                return True
        return False

    def cift_tiklaninca(self, fonksiyon):
        self.cellDoubleClicked.connect(lambda _s, _k: fonksiyon())

    def _bos_konumla(self):
        self._bos.setGeometry(0, 0, self.viewport().width(), self.viewport().height())

    def resizeEvent(self, olay):
        super().resizeEvent(olay)
        self._bos_konumla()


class FormPenceresi(QDialog):
    """Alan listesinden form üretir. alan: {anahtar, etiket, tur, secenekler, zorunlu, ipucu, en_az}
    tur: metin | tamsayi | ondalik | secim | uzun.  Form sadece biçimi denetler; iş kuralları servistedir."""

    def __init__(self, ebeveyn, baslik, alanlar, baslangic=None, aciklama=None, kaydet_metni="Kaydet"):
        super().__init__(ebeveyn)
        self.setWindowTitle(baslik)
        self.setMinimumWidth(440)
        self.alanlar = alanlar
        self.sonuc = None
        self._girdiler = {}

        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(26, 22, 26, 20)
        duzen.setSpacing(4)
        lbl = QLabel(baslik)
        lbl.setStyleSheet("font-size:15pt; font-weight:bold;")
        duzen.addWidget(lbl)
        if aciklama:
            ac = etiket(aciklama, "altBaslik")
            ac.setWordWrap(True)
            duzen.addWidget(ac)
        cizgi = QFrame()
        cizgi.setFixedSize(48, 3)
        cizgi.setStyleSheet(f"background:{RENK['vurgu']}; border-radius:1px;")
        duzen.addSpacing(8)
        duzen.addWidget(cizgi)
        duzen.addSpacing(10)

        for alan in alanlar:
            yazi = alan["etiket"] + ("" if alan.get("zorunlu", True) else "  (isteğe bağlı)")
            duzen.addWidget(etiket(yazi, "soluk"))
            girdi = self._girdi_olustur(alan)
            duzen.addWidget(girdi)
            if alan.get("ipucu"):
                ipucu = etiket(alan["ipucu"], "soluk")
                ipucu.setStyleSheet("color:#A0A6A9; font-size:8pt;")
                duzen.addWidget(ipucu)
            duzen.addSpacing(8)
            if baslangic is not None:
                self._deger_yaz(alan, al(baslangic, alan["anahtar"], ""))

        self._hata = etiket("", "hata")
        self._hata.setWordWrap(True)
        duzen.addWidget(self._hata)
        duzen.addSpacing(6)
        duzen.addLayout(dugme_satiri(dugme("Vazgeç", None, self.reject),
                                     self._kaydet_dugmesi(kaydet_metni), sag=True))

    def _kaydet_dugmesi(self, metin):
        btn = dugme(metin, "vurgu", self._kaydet)
        btn.setDefault(True)
        return btn

    def _girdi_olustur(self, alan):
        tur = alan.get("tur", "metin")
        if tur == "secim":
            girdi = QComboBox()
            for secenek in alan["secenekler"]:
                kod, yazi = secenek if isinstance(secenek, tuple) else (secenek, secenek)
                girdi.addItem(yazi, kod)
        elif tur == "tamsayi":
            girdi = QSpinBox()
            girdi.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
            girdi.setRange(alan.get("en_az", 0), 1_000_000)
        elif tur == "ondalik":
            girdi = QDoubleSpinBox()
            girdi.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
            girdi.setRange(alan.get("en_az", 0), 100_000_000)
            girdi.setDecimals(2)
            girdi.setSuffix(" ₺")
            girdi.setGroupSeparatorShown(True)
        elif tur == "uzun":
            girdi = QPlainTextEdit()
            girdi.setFixedHeight(74)
        else:
            girdi = QLineEdit()
            if alan.get("ipucu"):
                girdi.setPlaceholderText(alan["ipucu"])
        self._girdiler[alan["anahtar"]] = girdi
        return girdi

    def _deger_yaz(self, alan, deger):
        girdi = self._girdiler[alan["anahtar"]]
        if isinstance(girdi, QComboBox):
            yer = girdi.findData(deger)
            if yer >= 0:
                girdi.setCurrentIndex(yer)
        elif isinstance(girdi, QSpinBox):
            girdi.setValue(int(deger or 0))
        elif isinstance(girdi, QDoubleSpinBox):
            girdi.setValue(float(deger or 0))
        elif isinstance(girdi, QPlainTextEdit):
            girdi.setPlainText(str(deger))
        else:
            girdi.setText(str(deger))

    def _oku(self, alan):
        girdi = self._girdiler[alan["anahtar"]]
        if isinstance(girdi, QComboBox):
            return girdi.currentData()
        if isinstance(girdi, (QSpinBox, QDoubleSpinBox)):
            return girdi.value()
        if isinstance(girdi, QPlainTextEdit):
            return girdi.toPlainText().strip()
        return girdi.text().strip()

    def _kaydet(self):
        veri = {}
        for alan in self.alanlar:
            deger = self._oku(alan)
            if alan.get("zorunlu", True) and (deger == "" or deger is None):
                self._hata.setText(f"⚠  “{alan['etiket']}” alanı boş bırakılamaz.")
                self._girdiler[alan["anahtar"]].setFocus()
                return
            veri[alan["anahtar"]] = deger
        self.sonuc = veri
        self.accept()


class Hap(QWidget):
    """Yuvarlak uçlu, renkli küçük etiket (durum rozeti)."""

    def __init__(self, metin, renk):
        super().__init__()
        self.metin, self.renk = metin, QColor(renk)
        yazi = self.font()
        yazi.setBold(True)
        self.setFont(yazi)
        self.setFixedSize(self.fontMetrics().horizontalAdvance(metin) + 32, 28)

    def paintEvent(self, _olay):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        zemin = QColor(self.renk)
        zemin.setAlpha(34)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(zemin)
        p.drawRoundedRect(QRectF(self.rect()), 14, 14)
        p.setPen(self.renk)
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.metin)


class DetayPenceresi(QDialog):
    """Bir kaydın tamamını büyük pencerede gösterir: başlık, durum rozeti, bilgi alanları,
    uzun metin (not/açıklama) ve işlem düğmeleri. Düğmeye basılınca pencere kapanır,
    ardından o düğmenin işlemi çalışır (uyarı pencereleri detayın üstüne binmesin)."""

    def __init__(self, ebeveyn, baslik, ust=None, rozet=None, alanlar=(), uzun_baslik="Not",
                 uzun_metin=None, dugmeler=()):
        super().__init__(ebeveyn)
        self.setWindowTitle(baslik)
        self.setMinimumSize(640, 460)
        self.setSizeGripEnabled(True)
        self.secilen = None

        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.setSpacing(0)

        bant = QFrame()
        bant.setObjectName("detayBant")
        bd = QHBoxLayout(bant)
        bd.setContentsMargins(28, 22, 28, 20)
        sol = QVBoxLayout()
        sol.setSpacing(2)
        if ust:
            sol.addWidget(etiket(ust.upper(), "detayUst"))
        lbl = etiket(baslik, "detayBaslik")
        lbl.setWordWrap(True)
        lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        sol.addWidget(lbl)
        bd.addLayout(sol, 1)
        if rozet:
            bd.addWidget(Hap(*rozet), 0, Qt.AlignmentFlag.AlignTop)
        duzen.addWidget(bant)

        govde = QVBoxLayout()
        govde.setContentsMargins(28, 20, 28, 20)
        govde.setSpacing(14)
        izgara = QGridLayout()
        izgara.setHorizontalSpacing(24)
        izgara.setVerticalSpacing(14)
        for sira, (ad, deger) in enumerate(alanlar):
            kutu = QVBoxLayout()
            kutu.setSpacing(1)
            kutu.addWidget(etiket(ad.upper(), "statEtiket"))
            d = QLabel(str(deger) if deger not in (None, "") else "—")
            d.setWordWrap(True)
            d.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            d.setStyleSheet("font-size: 11pt;")
            kutu.addWidget(d)
            izgara.addLayout(kutu, sira // 3, sira % 3)
        for k in range(3):
            izgara.setColumnStretch(k, 1)
        govde.addLayout(izgara)

        if uzun_baslik:
            govde.addWidget(etiket(uzun_baslik.upper(), "statEtiket"))
            kutu = QPlainTextEdit()
            kutu.setObjectName("detayMetin")
            kutu.setReadOnly(True)
            kutu.setPlainText(uzun_metin if uzun_metin else "Not yazılmamış.")
            kutu.setMinimumHeight(140)
            govde.addWidget(kutu, 1)
        else:
            govde.addStretch()
        duzen.addLayout(govde, 1)

        alt = QFrame()
        alt.setObjectName("detayAlt")
        ad = QHBoxLayout(alt)
        ad.setContentsMargins(28, 14, 28, 14)
        ad.setSpacing(8)
        for metin, tur, ikon_adi, islem in dugmeler:
            ad.addWidget(dugme(metin, tur, lambda _d=False, i=islem: self._sec(i), ikon_adi))
        ad.addStretch()
        kapat = dugme("Kapat", None, self.reject)
        kapat.setDefault(not dugmeler)
        ad.addWidget(kapat)
        duzen.addWidget(alt)

    def _sec(self, islem):
        self.secilen = islem
        self.accept()


def detay_ac(ebeveyn, *args, **kwargs):
    """Detay penceresini açar; bir işlem düğmesine basıldıysa pencere kapandıktan sonra onu çalıştırır."""
    pencere = DetayPenceresi(ebeveyn, *args, **kwargs)
    if pencere.exec() == QDialog.DialogCode.Accepted and pencere.secilen is not None:
        pencere.secilen()


class Bildirim(QFrame):
    """Pencerenin sağ altında beliren, birkaç saniye sonra kaybolan bildirim balonu."""

    def __init__(self, ebeveyn):
        super().__init__(ebeveyn)
        self.setObjectName("bildirim")
        duzen = QHBoxLayout(self)
        duzen.setContentsMargins(14, 10, 18, 10)
        duzen.setSpacing(10)
        self._ikon = QLabel()
        self._ikon.setFixedSize(22, 22)
        self._ikon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._ikon.setStyleSheet(f"background:{RENK['iyi']}; border-radius:11px;")
        self._ikon.setPixmap(ikon("onay", "white", 14).pixmap(14, 14))
        duzen.addWidget(self._ikon)
        self._yazi = QLabel()
        self._yazi.setStyleSheet("color: white; background: transparent;")
        self._yazi.setWordWrap(True)
        self._yazi.setMaximumWidth(380)
        duzen.addWidget(self._yazi)
        self._efekt = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._efekt)
        self._anim = QPropertyAnimation(self._efekt, b"opacity", self)
        self._kaybol = QTimer(self)
        self._kaybol.setSingleShot(True)
        self._kaybol.timeout.connect(self._sondur)
        self._anim.finished.connect(lambda: self.hide() if self._efekt.opacity() < 0.05 else None)
        self.hide()

    def goster(self, mesaj):
        self._yazi.setText(mesaj)
        self._yazi.setFixedWidth(min(self._yazi.fontMetrics().horizontalAdvance(mesaj) + 6, 380))
        self.adjustSize()
        eb = self.parentWidget()
        hedef = QPoint(eb.width() - self.width() - 24, eb.height() - self.height() - 40)
        baslangic = self._efekt.opacity() if self.isVisible() else 0.0
        self.move(hedef + QPoint(0, 14))
        self.show()
        self.raise_()
        self._anim.stop()
        self._anim.setDuration(220)
        self._anim.setStartValue(baslangic)
        self._anim.setEndValue(1.0)
        self._anim.start()
        kay = QPropertyAnimation(self, b"pos", self)
        kay.setDuration(260)
        kay.setStartValue(hedef + QPoint(0, 14))
        kay.setEndValue(hedef)
        kay.setEasingCurve(QEasingCurve.Type.OutCubic)
        kay.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        self._kaybol.start(3600)

    def _sondur(self):
        self._anim.stop()
        self._anim.setDuration(400)
        self._anim.setStartValue(1.0)
        self._anim.setEndValue(0.0)
        self._anim.start()


def form_ac(ebeveyn, baslik, alanlar, baslangic=None, aciklama=None, kaydet_metni="Kaydet"):
    """Formu modal açar; iptal edilirse None, kaydedilirse değer sözlüğü döner."""
    pencere = FormPenceresi(ebeveyn, baslik, alanlar, baslangic, aciklama, kaydet_metni)
    if pencere.exec() == QDialog.DialogCode.Accepted:
        return pencere.sonuc
    return None


class Sayfa(QWidget):
    """Ana penceredeki her sayfanın iskeleti: başlık, alt başlık, sağ üst düğmeler, gövde."""

    BASLIK = ""
    ALT_BASLIK = ""

    def __init__(self, ana):
        super().__init__()
        self.ana = ana
        self.servis = ana.servis
        self.setObjectName("zemin")
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(30, 22, 30, 18)
        duzen.setSpacing(14)
        ust = QHBoxLayout()
        sol = QVBoxLayout()
        sol.setSpacing(0)
        self._baslik = etiket(self.BASLIK, "baslik")
        sol.addWidget(self._baslik)
        sol.addWidget(etiket(self.ALT_BASLIK, "altBaslik"))
        ust.addLayout(sol)
        ust.addStretch()
        self.ust_sag = QHBoxLayout()
        ust.addLayout(self.ust_sag)
        duzen.addLayout(ust)
        self.govde = QVBoxLayout()
        self.govde.setSpacing(14)
        duzen.addLayout(self.govde, 1)
        self.kur()

    @property
    def usta_id(self):
        return self.ana.usta.id

    def baslik_yaz(self, metin):
        self._baslik.setText(metin)

    def kur(self):
        """Alt sınıf widget'larını burada oluşturur."""

    def yenile(self):
        """Sayfa her gösterildiğinde verisini servisten yeniden çeker."""

    def ac(self, **_secenekler):
        """Başka sayfadan yönlendirilince (örn. belli bir dükkânla mesajlaşma) çağrılır."""
        self.yenile()

    def bildir(self, mesaj):
        self.ana.bildir(mesaj)
