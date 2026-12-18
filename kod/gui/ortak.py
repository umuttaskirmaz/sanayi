"""Arayüzün ortak parçaları: kayıttan alan okuma, güvenli çağrı, tablo, kart, form penceresi."""
import sqlite3

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QAbstractItemView, QAbstractSpinBox, QComboBox, QDialog, QDoubleSpinBox, QFrame,
                             QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox,
                             QPlainTextEdit, QPushButton, QSpinBox, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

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


def dugme(metin, tur=None, tiklaninca=None):
    btn = QPushButton(metin)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    if tur:
        btn.setProperty("tur", tur)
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


def logo(boyut=34):
    """Turuncu kare içinde "SE" harfleri (emoji yerine; her bilgisayarda aynı görünür)."""
    lbl = QLabel("SE")
    lbl.setFixedSize(boyut, boyut)
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lbl.setStyleSheet(f"background:{RENK['vurgu']}; color:white; font-weight:bold; "
                      f"border-radius:{boyut // 5}px; font-size:{max(boyut // 3, 9)}pt;")
    return lbl


class Kart(QFrame):
    """Beyaz, yuvarlak köşeli kutu. icerik: QVBoxLayout"""

    def __init__(self, bosluk=16):
        super().__init__()
        self.setObjectName("kart")
        self.icerik = QVBoxLayout(self)
        self.icerik.setContentsMargins(bosluk, bosluk, bosluk, bosluk)
        self.icerik.setSpacing(10)


class StatKart(Kart):
    def __init__(self, baslik, renk):
        super().__init__(bosluk=0)
        serit = QFrame()
        serit.setFixedHeight(4)
        serit.setStyleSheet(f"background:{renk}; border-top-left-radius:10px; border-top-right-radius:10px;")
        self.icerik.addWidget(serit)
        ic = QVBoxLayout()
        ic.setContentsMargins(16, 10, 16, 14)
        ic.addWidget(etiket(baslik.upper(), "statEtiket"))
        self.sayi = QLabel("–")
        self.sayi.setStyleSheet(f"font-size:19pt; font-weight:bold; color:{renk};")
        ic.addWidget(self.sayi)
        self.icerik.addLayout(ic)

    def yaz(self, metin):
        self.sayi.setText(str(metin))


class _SiraliItem(QTableWidgetItem):
    """Sayısal kolonlar yazı gibi değil, sayı gibi sıralansın."""

    def __lt__(self, diger):
        a = self.data(Qt.ItemDataRole.UserRole + 1)
        b = diger.data(Qt.ItemDataRole.UserRole + 1)
        if a is not None and b is not None:
            return a < b
        return super().__lt__(diger)


class Tablo(QTableWidget):
    """kolonlar: [(başlık, genişlik, hizalama), ...]  genişlik 0 ise kolon esner.
    hizalama: 'sol', 'orta', 'sag'"""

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
        for sira, (_b, genislik, hiza) in enumerate(kolonlar):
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
                hucre = _SiraliItem("" if gosterim is None else str(gosterim))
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
        cizgi.setStyleSheet(f"background:{RENK['vurgu']};")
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
        duzen.setContentsMargins(30, 24, 30, 18)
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
