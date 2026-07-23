from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QCheckBox, QWidget, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money


class SupplierDebtsScreen(BaseScreen):
    """شاشة مديونيات المشتريات (مجمعة بالمورد)."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self.show_settled = False
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header ─────────────────────────────────────────────────
        header = QHBoxLayout()
        
        # زر رجوع
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        # العنوان
        title = QLabel("💰 مديونيات المشتريات (مجمعة بالمورد)")
        title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }
        """)
        
        header.addWidget(back_btn)
        header.addStretch()
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # ── Options Bar ────────────────────────────────────────────
        options_widget = QWidget()
        options_layout = QHBoxLayout(options_widget)
        options_layout.setContentsMargins(0, 0, 0, 0)

        # Checkbox لعرض الموردين الحاصلين
        self.settled_checkbox = QCheckBox("عرض الموردين الحاصلين (الأرشيف)")
        self.settled_checkbox.setStyleSheet("""
            QCheckBox {
                color: #94a3b8;
                font-size: 13px;
                background: transparent;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #475569;
                border-radius: 4px;
                background-color: #1e293b;
            }
            QCheckBox::indicator:checked {
                background-color: #22c55e;
                border-color: #22c55e;
            }
        """)
        self.settled_checkbox.stateChanged.connect(self._toggle_settled)
        options_layout.addWidget(self.settled_checkbox)

        options_layout.addStretch()

        layout.addWidget(options_widget)

        # ── Table ──────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "اسم المورد",
            "عدد الفواتير المعلقة",
            "إجمالي المديونية",
            "إجمالي المدفوع",
            "إجمالي المتبقي",
            "الحالة"
        ])
        self.table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1e293b;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item {
                padding: 12px;
            }
            QHeaderView::section {
                background-color: #0f172a;
                color: #f59e0b;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        # Stretch columns
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # اسم المورد
        for i in range(1, 6):
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        # Double click event
        self.table.doubleClicked.connect(self._on_supplier_double_click)

        layout.addWidget(self.table)

        # ── Bottom Tip ─────────────────────────────────────────────
        tip_widget = QWidget()
        tip_widget.setStyleSheet("""
            QWidget {
                background-color: #fbbf24;
                border-radius: 8px;
            }
        """)
        tip_widget.setFixedHeight(40)
        tip_layout = QHBoxLayout(tip_widget)
        tip_layout.setContentsMargins(15, 5, 15, 5)

        # أيقونة لمبة
        bulb_icon = QLabel("💡")
        bulb_icon.setStyleSheet("font-size: 20px; background: transparent;")
        tip_layout.addWidget(bulb_icon)

        # نص التلميح
        tip_text = QLabel("اضغط مرتين (Double Click) على اسم المورد لعرض فواتيره وسدادها")
        tip_text.setStyleSheet("""
            QLabel {
                color: #1e293b;
                font-size: 13px;
                background: transparent;
                font-weight: bold;
            }
        """)
        tip_layout.addWidget(tip_text)
        tip_layout.addStretch()

        layout.addWidget(tip_widget)

        # ── Refresh Button ─────────────────────────────────────────
        refresh_btn = QPushButton("تحديث القائمة")
        refresh_btn.setFixedHeight(45)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #a855f7;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #9333ea; }
        """)
        refresh_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(refresh_btn)

    def _toggle_settled(self, state):
        """تفعيل/إلغاء عرض الموردين الحاصلين."""
        self.show_settled = (state == Qt.CheckState.Checked.value)
        self.refresh()

    def _on_supplier_double_click(self, index):
        """عند الضغط المزدوج على اسم المورد."""
        row = index.row()
        supplier_name_item = self.table.item(row, 0)
        if supplier_name_item:
            supplier_name = supplier_name_item.text()
            # هنا هتفتح شاشة تفاصيل المورد
            from utils.helpers import info
            info(self, "تفاصيل المورد", f"سيتم عرض فواتير المورد: {supplier_name}")

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات وعرض مديونيات الموردين."""
        suppliers = db_manager.get_all_suppliers()
        self.table.setRowCount(0)  # مسح البيانات القديمة

        for supplier in suppliers:
            # هنا تحتاج تجيب البيانات من الداتابيز
            # pending_invoices = db_manager.get_supplier_pending_invoices(supplier["id"])
            # total_debt = db_manager.get_supplier_total_debt(supplier["id"])
            # total_paid = db_manager.get_supplier_total_paid(supplier["id"])
            # remaining = total_debt - total_paid
            
            # بيانات تجريبية
            pending_invoices = 0
            total_debt = 0.0
            total_paid = 0.0
            remaining = 0.0

            # لو مفيش مديونية ومش عايزين نعرض الحاصلين، نتجاهل المورد
            if remaining == 0 and not self.show_settled:
                continue

            row = self.table.rowCount()
            self.table.insertRow(row)

            # اسم المورد
            name_item = QTableWidgetItem(supplier["name"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 0, name_item)

            # عدد الفواتير المعلقة
            invoices_item = QTableWidgetItem(str(pending_invoices))
            invoices_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 1, invoices_item)

            # إجمالي المديونية
            debt_item = QTableWidgetItem(fmt_money(total_debt))
            debt_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            debt_item.setForeground(QColor("#ef4444"))
            self.table.setItem(row, 2, debt_item)

            # إجمالي المدفوع
            paid_item = QTableWidgetItem(fmt_money(total_paid))
            paid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            paid_item.setForeground(QColor("#22c55e"))
            self.table.setItem(row, 3, paid_item)

            # إجمالي المتبقي
            remaining_item = QTableWidgetItem(fmt_money(remaining))
            remaining_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if remaining > 0:
                remaining_item.setForeground(QColor("#f59e0b"))
            self.table.setItem(row, 4, remaining_item)

            # الحالة
            status = "مستحق" if remaining > 0 else "مُسدد"
            status_item = QTableWidgetItem(status)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if status == "مستحق":
                status_item.setForeground(QColor("#ef4444"))
            else:
                status_item.setForeground(QColor("#22c55e"))
            self.table.setItem(row, 5, status_item)