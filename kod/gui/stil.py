"""Renkler ve uygulamanın Qt stil sayfası (QSS)."""

RENK = {
    "zemin": "#F3F0EA",
    "kart": "#FFFFFF",
    "yan": "#1F2A30",
    "yan_hover": "#2B3940",
    "yan_yazi": "#C9D1D4",
    "yazi": "#1F2A30",
    "soluk": "#6B7378",
    "vurgu": "#E8672A",
    "vurgu_koyu": "#C9531B",
    "cizgi": "#DDD7CC",
    "baslik_zemin": "#ECE7DD",
    "secili": "#FBE3D6",
    "iyi": "#2E7D4F",
    "uyari": "#B7791F",
    "kotu": "#B4372B",
}

STIL = f"""
QWidget {{
    font-family: "Segoe UI";
    font-size: 10pt;
    color: {RENK['yazi']};
}}
QMainWindow, QDialog, #zemin {{ background: {RENK['zemin']}; }}
QDialog {{ background: {RENK['kart']}; }}

#yanMenu {{ background: {RENK['yan']}; }}
#yanMenu QLabel {{ color: white; }}
#yanMenu QLabel#marka {{ font-size: 14pt; font-weight: bold; }}
#kimlik {{ background: {RENK['yan_hover']}; border-radius: 8px; }}
#kimlik QLabel#kimlikAlt {{ color: {RENK['yan_yazi']}; font-size: 9pt; }}
#yanMenu QPushButton {{
    text-align: left; padding: 10px 22px; border: none; border-radius: 0;
    color: {RENK['yan_yazi']}; background: transparent; font-size: 11pt;
}}
#yanMenu QPushButton:hover {{ background: {RENK['yan_hover']}; }}
#yanMenu QPushButton:checked {{ background: {RENK['vurgu']}; color: white; font-weight: bold; }}

#kart {{ background: {RENK['kart']}; border: 1px solid {RENK['cizgi']}; border-radius: 10px; }}
#kart QLabel {{ background: transparent; }}
QLabel#baslik {{ font-size: 20pt; font-weight: bold; }}
QLabel#altBaslik {{ color: {RENK['soluk']}; }}
QLabel#bolum {{ font-size: 11pt; font-weight: bold; }}
QLabel#soluk {{ color: {RENK['soluk']}; font-size: 9pt; }}
QLabel#hata {{ color: {RENK['kotu']}; }}
QLabel#statEtiket {{ color: {RENK['soluk']}; font-size: 8pt; font-weight: bold; }}

QPushButton {{
    background: {RENK['baslik_zemin']}; border: none; border-radius: 6px;
    padding: 8px 16px; color: {RENK['yazi']};
}}
QPushButton:hover {{ background: {RENK['cizgi']}; }}
QPushButton[tur="vurgu"] {{ background: {RENK['vurgu']}; color: white; font-weight: bold; }}
QPushButton[tur="vurgu"]:hover {{ background: {RENK['vurgu_koyu']}; }}
QPushButton[tur="tehlike"] {{ background: #F6DCD8; color: {RENK['kotu']}; }}
QPushButton[tur="tehlike"]:hover {{ background: #EFC6BF; }}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QPlainTextEdit {{
    background: white; border: 1px solid {RENK['cizgi']}; border-radius: 6px; padding: 6px 8px;
    selection-background-color: {RENK['secili']}; selection-color: {RENK['yazi']};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QPlainTextEdit:focus {{
    border: 1px solid {RENK['vurgu']};
}}
QComboBox QAbstractItemView {{
    background: white; selection-background-color: {RENK['secili']}; selection-color: {RENK['yazi']};
}}

QTableWidget, QListWidget {{
    background: white; border: none; alternate-background-color: #FAF8F4;
    selection-background-color: {RENK['secili']}; selection-color: {RENK['yazi']};
    gridline-color: transparent; outline: 0;
}}
QTableWidget::item {{ padding: 4px 6px; }}
QTableWidget::item:selected {{ background: {RENK['secili']}; color: {RENK['yazi']}; }}
QListWidget::item {{ padding: 10px 12px; border-bottom: 1px solid #F0ECE4; }}
QListWidget::item:selected {{ background: {RENK['secili']}; color: {RENK['yazi']}; }}
QHeaderView::section {{
    background: {RENK['baslik_zemin']}; border: none; padding: 7px 8px;
    font-weight: bold; font-size: 9pt;
}}

QTabWidget::pane {{ border: 1px solid {RENK['cizgi']}; background: white; border-radius: 8px; top: -1px; }}
QTabBar::tab {{
    background: {RENK['baslik_zemin']}; padding: 8px 18px; margin-right: 2px;
    border-top-left-radius: 6px; border-top-right-radius: 6px;
}}
QTabBar::tab:selected {{ background: white; color: {RENK['vurgu_koyu']}; font-weight: bold; }}

QScrollArea {{ border: none; background: transparent; }}
#sohbetIc {{ background: #FAF8F4; }}
#balonBen {{ background: {RENK['secili']}; border-radius: 10px; }}
#balonO {{ background: white; border: 1px solid {RENK['cizgi']}; border-radius: 10px; }}

#detayBant {{ background: {RENK['baslik_zemin']}; border-bottom: 1px solid {RENK['cizgi']}; }}
QLabel#detayUst {{ color: {RENK['vurgu']}; font-size: 8pt; font-weight: bold; }}
QLabel#detayBaslik {{ font-size: 16pt; font-weight: bold; }}
#detayAlt {{ background: #FAF8F4; border-top: 1px solid {RENK['cizgi']}; }}
QPlainTextEdit#detayMetin {{
    background: #FAF8F4; border: 1px solid {RENK['cizgi']}; border-radius: 8px;
    padding: 10px 12px; font-size: 11pt;
}}
#bildirim {{ background: {RENK['yan']}; border-radius: 10px; }}
QLabel#ipucu {{ color: #8C9396; font-size: 8.5pt; }}
QPushButton {{ icon-size: 16px; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #CFC8BB; border-radius: 4px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: #B9B1A3; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #CFC8BB; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

QStatusBar {{ background: {RENK['baslik_zemin']}; color: {RENK['soluk']}; }}
QMessageBox {{ background: white; }}
QToolTip {{ background: {RENK['yan']}; color: white; border: none; padding: 4px; }}
"""
