DARK_THEME = """
/* ═══════════════════════════════════════════════════════════════
   EL ASLY SYSTEM - Professional Dark Theme v2.0
   ═══════════════════════════════════════════════════════════════ */

QMainWindow, QDialog, QWidget {
    color: #e2e8f0;
    font-family: 'Segoe UI', 'Cairo', 'Arial', sans-serif;
    font-size: 13px;
}

/* ─── Sidebar ── */
QWidget#sidebar {
    background-color: #0a0c12;
    border-left: 1px solid #1a1d28;
}

/* ─── Header ─── */
QWidget#header {
    background-color: #0a0c12;
    border-bottom: 1px solid #1a1d28;
}

/* ─── Buttons ─── */
QPushButton {
    background-color: #1e2128;
    color: #e2e8f0;
    border: 1px solid #2a2f3a;
    border-radius: 6px;
    padding: 7px 16px;
    font-size: 13px;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #2a2f3a;
    border-color: #3a8ee0;
}
QPushButton:pressed {
    background-color: #161820;
}
QPushButton:disabled {
    background-color: #161820;
    color: #555;
    border-color: #1a1d28;
}

QPushButton#btn_green {
    background-color: #22c55e;
    color: white;
    border: none;
    font-weight: bold;
}
QPushButton#btn_green:hover { background-color: #16a34a; }
QPushButton#btn_green:pressed { background-color: #15803d; }

QPushButton#btn_red {
    background-color: #ef4444;
    color: white;
    border: none;
    font-weight: bold;
}
QPushButton#btn_red:hover { background-color: #dc2626; }
QPushButton#btn_red:pressed { background-color: #b91c1c; }

QPushButton#btn_blue {
    background-color: #3b82f6;
    color: white;
    border: none;
    font-weight: bold;
}
QPushButton#btn_blue:hover { background-color: #2563eb; }
QPushButton#btn_blue:pressed { background-color: #1d4ed8; }

QPushButton#btn_orange {
    background-color: #f59e0b;
    color: #0f1117;
    border: none;
    font-weight: bold;
}
QPushButton#btn_orange:hover { background-color: #d97706; }

QPushButton#btn_gold {
    background-color: #fbbf24;
    color: #0f1117;
    border: none;
    font-weight: bold;
}
QPushButton#btn_gold:hover { background-color: #f59e0b; }

/* ─── Nav Buttons ─── */
QPushButton#nav_btn {
    background-color: transparent;
    color: #5a6480;
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    text-align: right;
    font-size: 12px;
    font-weight: normal;
}
QPushButton#nav_btn:hover {
    background-color: #111629;
    color: #90aad4;
}
QPushButton#nav_btn[active="true"] {
    background-color: #1a3260;
    color: #90c4ff;
    font-weight: bold;
    border-left: 3px solid #3b82f6;
}

/* ─── Input Fields ── */
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #161820;
    color: #e2e8f0;
    border: 1px solid #2a2f3a;
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: #3b82f6;
    selection-color: white;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #3b82f6;
    background-color: #1a1e28;
}
QLineEdit:disabled {
    background-color: #0f1117;
    color: #666;
}

QComboBox {
    background-color: #161820;
    color: #e2e8f0;
    border: 1px solid #2a2f3a;
    border-radius: 6px;
    padding: 6px 10px;
    min-height: 20px;
}
QComboBox:focus { border-color: #3b82f6; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background-color: #161820;
    color: #e2e8f0;
    selection-background-color: #3b82f6;
    selection-color: white;
    border: 1px solid #2a2f3a;
    outline: none;
}

QDateEdit {
    background-color: #161820;
    color: #e2e8f0;
    border: 1px solid #2a2f3a;
    border-radius: 6px;
    padding: 6px 10px;
    min-height: 20px;
}
QDateEdit:focus { border-color: #3b82f6; }
QDateEdit::drop-down { border: none; width: 24px; }

QSpinBox, QDoubleSpinBox {
    background-color: #161820;
    color: #e2e8f0;
    border: 1px solid #2a2f3a;
    border-radius: 6px;
    padding: 6px 10px;
    min-height: 20px;
}
QSpinBox:focus, QDoubleSpinBox:focus { border-color: #3b82f6; }

/* ── Tables ─── */
QTableWidget {
    background-color: #0a0c12;
    color: #e2e8f0;
    border: 1px solid #1a1d28;
    gridline-color: #1a1d28;
    selection-background-color: #1e4d8c;
    selection-color: white;
    alternate-background-color: #0f1117;
    border-radius: 8px;
}
QTableWidget::item { padding: 6px 10px; border: none; }
QTableWidget::item:selected {
    background-color: #1e4d8c;
    color: white;
}
QHeaderView::section {
    background-color: #161820;
    color: #94a3b8;
    padding: 8px 10px;
    border: none;
    border-bottom: 2px solid #2a2f3a;
    font-weight: bold;
    font-size: 12px;
}
QHeaderView::section:horizontal { border-bottom: 2px solid #2a2f3a; }

/* ─── Scrollbars ─── */
QScrollBar:vertical {
    background: #0a0c12;
    width: 8px;
    border-radius: 4px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #2a2f3a;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #3b82f6; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }

QScrollBar:horizontal {
    background: #0a0c12;
    height: 8px;
    border-radius: 4px;
    margin: 0;
}
QScrollBar::handle:horizontal {
    background: #2a2f3a;
    border-radius: 4px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover { background: #3b82f6; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }

/* ─── Labels ─── */
QLabel { color: #e2e8f0; background: transparent; }
QLabel#title_label { color: #f59e0b; font-size: 18px; font-weight: bold; }
QLabel#section_label { color: #f59e0b; font-size: 15px; font-weight: bold; }
QLabel#stat_value { color: #f59e0b; font-size: 22px; font-weight: bold; }

/* ─── GroupBox ─── */
QGroupBox {
    border: 1px solid #1a1d28;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 12px;
    color: #94a3b8;
    font-weight: bold;
    font-size: 13px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top right;
    padding: 0 8px;
}

/* ─── CheckBox ─── */
QCheckBox { color: #e2e8f0; spacing: 6px; }
QCheckBox::indicator {
    width: 16px; height: 16px;
    border: 1px solid #2a2f3a;
    border-radius: 4px;
    background: #161820;
}
QCheckBox::indicator:checked { background: #3b82f6; border-color: #3b82f6; }

/* ─── Tabs ─── */
QTabWidget::pane {
    border: 1px solid #1a1d28;
    background: #0f1117;
    border-radius: 4px;
}
QTabBar::tab {
    background: #0a0c12;
    color: #94a3b8;
    padding: 8px 18px;
    border: 1px solid #1a1d28;
    border-bottom: none;
    border-radius: 6px 6px 0 0;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background: #1e4d8c;
    color: white;
    font-weight: bold;
}
QTabBar::tab:hover:!selected {
    background: #161820;
    color: #3b82f6;
}

/* ─── MessageBox ─── */
QMessageBox {
    background-color: #0f1117;
    color: #e2e8f0;
}
QMessageBox QLabel { color: #e2e8f0; }
QMessageBox QPushButton {
    min-width: 80px;
    padding: 7px 16px;
}

/* ─── Splitter ─── */
QSplitter::handle { background: #1a1d28; }

/* ─── StatusBar ─── */
QStatusBar {
    background: #0a0c12;
    color: #94a3b8;
    border-top: 1px solid #1a1d28;
}

/* ─── Separator ─── */
QFrame#separator {
    background-color: #1a1d28;
    max-height: 1px;
}

/* ─── Cards ─── */
QWidget#card {
    background-color: #161820;
    border-radius: 10px;
    border: 1px solid #1a1d28;
}

/* Finance Cards - ألوان الكروت المالية */
QWidget#finance_card_green {
    background-color: #16a34a !important;
    border-radius: 12px;
}
QWidget#finance_card_blue {
    background-color: #2563eb !important;
    border-radius: 12px;
}
QWidget#finance_card_red {
    background-color: #dc2626 !important;
    border-radius: 12px;
}
QWidget#finance_card_purple {
    background-color: #9333ea !important;
    border-radius: 12px;
}
"""

SHORTAGE_THEME = """
QTableWidget {
    background-color: #1a0a0a;
    color: #ffaaaa;
    border: 1px solid #3a1a1a;
    gridline-color: #2a1a1a;
    selection-background-color: #b91c1c;
    selection-color: white;
    border-radius: 8px;
}
QTableWidget::item { padding: 6px 10px; }
QHeaderView::section {
    background-color: #161820;
    color: #ef4444;
    padding: 8px 10px;
    border: none;
    border-bottom: 2px solid #3a1a1a;
    font-weight: bold;
}
"""