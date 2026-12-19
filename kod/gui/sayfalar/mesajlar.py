"""Mesajlar: soldaki listede konuşmalar, sağda seçili dükkânla sohbet."""
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (QComboBox, QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
                             QListWidget, QListWidgetItem, QMenu, QScrollArea, QVBoxLayout,
                             QWidget)

from gui.ortak import Kart, Sayfa, al, bilgi, dugme, dugme_satiri, etiket, guvenli, onayla
from gui.stil import RENK


class MesajBalonu(QFrame):
    def __init__(self, mesaj, benden, sil):
        super().__init__()
        self.setObjectName("balonBen" if benden else "balonO")
        self.setMaximumWidth(460)
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(12, 8, 12, 6)
        duzen.setSpacing(2)
        metin = QLabel(al(mesaj, "metin"))
        metin.setWordWrap(True)
        # kısa mesajlar tek satırda kalsın, uzunlar en fazla 420px genişlikte kırılsın
        metin.setMinimumWidth(min(metin.fontMetrics().horizontalAdvance(metin.text()) + 6, 420))
        metin.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        duzen.addWidget(metin)
        alt = etiket(str(al(mesaj, "tarih"))[:16] + ("   ✓✓" if benden and al(mesaj, "okundu") else ""),
                     "soluk")
        alt.setStyleSheet("font-size:8pt;")
        alt.setAlignment(Qt.AlignmentFlag.AlignRight)
        duzen.addWidget(alt)
        if benden:
            self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            self.customContextMenuRequested.connect(lambda konum: self._menu(konum, sil))
            self.setToolTip("Silmek için sağ tıkla")

    def _menu(self, konum, sil):
        menu = QMenu(self)
        menu.addAction("Mesajı sil", sil)
        menu.exec(self.mapToGlobal(konum))


class DukkanSecPenceresi(QDialog):
    def __init__(self, ebeveyn, ustalar):
        super().__init__(ebeveyn)
        self.setWindowTitle("Yeni mesaj")
        self.setMinimumWidth(380)
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(24, 20, 24, 18)
        duzen.addWidget(etiket("Kime yazmak istiyorsun?", "bolum"))
        self.secim = QComboBox()
        for usta in ustalar:
            self.secim.addItem(f"{al(usta, 'dukkan_adi')} — {al(usta, 'ad_soyad')}", al(usta, "id"))
        duzen.addWidget(self.secim)
        duzen.addSpacing(8)
        duzen.addLayout(dugme_satiri(dugme("Vazgeç", None, self.reject),
                                     dugme("Yaz", "vurgu", self.accept), sag=True))


class MesajlarSayfasi(Sayfa):
    BASLIK = "Mesajlar"
    ALT_BASLIK = "Sanayideki esnafla uygulama içinden yazış"

    def kur(self):
        self.ust_sag.addWidget(dugme("Yeni mesaj", "vurgu", self._yeni, "mesaj"))
        satir = QHBoxLayout()
        satir.setSpacing(14)

        sol = Kart(bosluk=0)
        sol.setFixedWidth(300)
        self.liste = QListWidget()
        self.liste.currentItemChanged.connect(lambda *_: self._konusma_sec())
        sol.icerik.addWidget(self.liste)
        self.liste_bos = etiket("Henüz mesajın yok.\n“+ Yeni mesaj” ile başla.", "soluk")
        self.liste_bos.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sol.icerik.addWidget(self.liste_bos)
        satir.addWidget(sol)

        sag = Kart(bosluk=0)
        ust = QHBoxLayout()
        ust.setContentsMargins(18, 14, 18, 10)
        self.karsi_baslik = etiket("Bir konuşma seç", "bolum")
        ust.addWidget(self.karsi_baslik)
        ust.addStretch()
        self.karsi_alt = etiket("", "soluk")
        ust.addWidget(self.karsi_alt)
        sag.icerik.addLayout(ust)

        self.kaydirma = QScrollArea()
        self.kaydirma.setWidgetResizable(True)
        self.sohbet = QWidget()
        self.sohbet.setObjectName("sohbetIc")
        self.sohbet_duzen = QVBoxLayout(self.sohbet)
        self.sohbet_duzen.setContentsMargins(18, 14, 18, 14)
        self.sohbet_duzen.setSpacing(8)
        self.kaydirma.setWidget(self.sohbet)
        sag.icerik.addWidget(self.kaydirma, 1)

        yaz = QHBoxLayout()
        yaz.setContentsMargins(14, 10, 14, 14)
        self.girdi = QLineEdit()
        self.girdi.setPlaceholderText("Mesaj yaz… (Enter ile gönder)")
        self.girdi.setMaxLength(500)
        self.girdi.returnPressed.connect(self._gonder)
        yaz.addWidget(self.girdi, 1)
        self.gonder_btn = dugme("Gönder", "vurgu", self._gonder, "ayirt")
        yaz.addWidget(self.gonder_btn)
        sag.icerik.addLayout(yaz)
        satir.addWidget(sag, 1)
        self.govde.addLayout(satir, 1)

        self._aktif_id = None
        self._ustalar = {}
        self._yazma_aktif(False)

    def _yazma_aktif(self, aktif):
        self.girdi.setEnabled(aktif)
        self.gonder_btn.setEnabled(aktif)

    # ---------- liste ----------
    def ac(self, diger_usta_id=None, taslak=None, **_):
        if diger_usta_id is not None:
            self._aktif_id = diger_usta_id
        self.yenile()
        if taslak:
            self.girdi.setText(taslak)
            self.girdi.setFocus()

    def yenile(self):
        _, ustalar = guvenli(self, self.servis.usta_listele)
        self._ustalar = {al(u, "id"): u for u in (ustalar or [])}
        _, konusmalar = guvenli(self, self.servis.konusmalar, usta_id=self.usta_id)
        konusmalar = konusmalar or []
        ids = [al(k, "id") for k in konusmalar]
        if self._aktif_id is not None and self._aktif_id not in ids and self._aktif_id in self._ustalar:
            konusmalar = [None] + konusmalar  # henüz mesajı olmayan yeni konuşma en üstte
            ids = [self._aktif_id] + ids

        self.liste.blockSignals(True)
        self.liste.clear()
        for k, diger_id in zip(konusmalar, ids):
            if k is None:
                metin = f"{al(self._ustalar[diger_id], 'dukkan_adi')}\nYeni konuşma"
            else:
                son = al(al(k, "son_mesaj"), "metin")
                son = son if len(son) <= 34 else son[:33] + "…"
                metin = f"{al(k, 'dukkan_adi')}\n{son}"
                if al(k, "okunmamis", 0):
                    metin = f"{al(k, 'dukkan_adi')}   ● {al(k, 'okunmamis')}\n{son}"
            oge = QListWidgetItem(metin)
            oge.setData(Qt.ItemDataRole.UserRole, diger_id)
            if k is not None and al(k, "okunmamis", 0):
                yazi = oge.font()
                yazi.setBold(True)
                oge.setFont(yazi)
            self.liste.addItem(oge)
            if diger_id == self._aktif_id:
                self.liste.setCurrentItem(oge)
        self.liste.blockSignals(False)
        self.liste_bos.setVisible(self.liste.count() == 0)
        self.liste.setVisible(self.liste.count() > 0)
        self._sohbeti_goster()

    def _konusma_sec(self):
        oge = self.liste.currentItem()
        if oge is None:
            return
        self._aktif_id = oge.data(Qt.ItemDataRole.UserRole)
        self._sohbeti_goster()
        # okundu bilgisi değişti: listeyi ve menü rozetini tazele
        QTimer.singleShot(0, self._listeyi_tazele)

    def _listeyi_tazele(self):
        secili = self._aktif_id
        self.yenile()
        self._aktif_id = secili
        self.ana.rozetleri_guncelle()

    # ---------- sohbet ----------
    def _temizle(self):
        while self.sohbet_duzen.count():
            oge = self.sohbet_duzen.takeAt(0)
            if oge.widget():
                oge.widget().hide()
                oge.widget().deleteLater()
            elif oge.layout():
                while oge.layout().count():
                    alt = oge.layout().takeAt(0)
                    if alt.widget():
                        alt.widget().hide()
                        alt.widget().deleteLater()

    def _sohbeti_goster(self):
        self._temizle()
        if self._aktif_id is None or self._aktif_id not in self._ustalar:
            self.karsi_baslik.setText("Bir konuşma seç")
            self.karsi_alt.setText("")
            self._yazma_aktif(False)
            self.sohbet_duzen.addStretch()
            return
        usta = self._ustalar[self._aktif_id]
        self.karsi_baslik.setText(al(usta, "dukkan_adi"))
        self.karsi_alt.setText(f"{al(usta, 'ad_soyad')} · ☎ {al(usta, 'telefon')}")
        self._yazma_aktif(True)
        _, mesajlar = guvenli(self, self.servis.konusma_mesajlari, usta_id=self.usta_id,
                              diger_usta_id=self._aktif_id)
        self.sohbet_duzen.addStretch()
        if not mesajlar:
            bos = etiket("Henüz mesaj yok. İlk mesajı sen yaz.", "soluk")
            bos.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sohbet_duzen.addWidget(bos)
        for mesaj in mesajlar or []:
            benden = mesaj.benden_mi(self.usta_id)
            satir = QHBoxLayout()
            balon = MesajBalonu(mesaj, benden, lambda m=mesaj: self._sil(m))
            if benden:
                satir.addStretch()
                satir.addWidget(balon)
            else:
                satir.addWidget(balon)
                satir.addStretch()
            self.sohbet_duzen.addLayout(satir)
        QTimer.singleShot(30, lambda: self.kaydirma.verticalScrollBar().setValue(
            self.kaydirma.verticalScrollBar().maximum()))

    def _gonder(self):
        if self._aktif_id is None:
            return
        basarili, _ = guvenli(self, self.servis.mesaj_gonder, gonderen_usta_id=self.usta_id,
                              alici_usta_id=self._aktif_id, metin=self.girdi.text())
        if basarili:
            self.girdi.clear()
            self.yenile()

    def _sil(self, mesaj):
        if not onayla(self, "Mesajı sil", "Bu mesaj silinsin mi?"):
            return
        basarili, _ = guvenli(self, self.servis.mesaj_sil, mesaj_id=al(mesaj, "id"),
                              usta_id=self.usta_id)
        if basarili:
            self.yenile()
            self.bildir("Mesaj silindi.")

    def _yeni(self):
        digerleri = [u for uid, u in self._ustalar.items() if uid != self.usta_id]
        if not digerleri:
            bilgi(self, "Dükkân yok", "Mesaj atabileceğin başka dükkân kayıtlı değil.")
            return
        pencere = DukkanSecPenceresi(self, digerleri)
        if pencere.exec() == QDialog.DialogCode.Accepted:
            self.ac(diger_usta_id=pencere.secim.currentData())
            self.girdi.setFocus()
