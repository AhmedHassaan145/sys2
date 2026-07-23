from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import info, error


class ShortageScreen(BaseScreen):
    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header ─────────────────────────────────────────────────
        header = QHBoxLayout()
        
        # زرار رجوع
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        # العنوان مع الأيقونة
        title = QLabel("⚠️ تنبيهات النواقص")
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

        # ── Info Box ──────────────────────────────────────────────
        info_box = QWidget()
        info_box.setStyleSheet("""
            QWidget {
                background-color: #fef3c7;
                border-radius: 8px;
                padding: 15px;
                border: 1px solid #f59e0b;
            }
        """)
        info_layout = QHBoxLayout(info_box)
        
        warning_icon = QLabel("⚠️")
        warning_icon.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 24px;
                background: transparent;
            }
        """)
        info_layout.addWidget(warning_icon)
        
        info_text = QLabel("المنتجات التالية وصلت إلى الحد الأدنى أو أقل منه وتحتاج إلى إعادة شراء:")
        info_text.setStyleSheet("""
            QLabel {
                color: #92400e;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
            }
        """)
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        info_layout.addStretch()
        
        layout.addWidget(info_box)

        # ── Table ─────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "شراء", "الوحدة", "الكمية", "الاسم", "الكود"
        ])
        self.table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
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
                background-color: #dc2626;
                color: white;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #b91c1c;
                font-weight: bold;
                font-size: 14px;
            }
            QTableWidget::item:selected {
                background-color: #3b82f6;
            }
        """)
        
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 2, 4]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.table)

        # ── Bottom Button ─────────────────────────────────────────
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()
        
        refresh_btn = QPushButton("🔄 تحديث")
        refresh_btn.setFixedHeight(45)
        refresh_btn.setFixedWidth(150)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                font-size: 15px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #b91c1c; }
        """)
        refresh_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        refresh_btn.clicked.connect(self.refresh)
        bottom_layout.addWidget(refresh_btn)
        
        layout.addLayout(bottom_layout)

    def _go_back(self):
        if self.parent_window and hasattr(self.parent_window, 'sections_stack'):
            self.parent_window.sections_stack.setCurrentIndex(0)

    def _go_purchase(self, product):
        info(self, "توجيه", f"سيتم الانتقال لإضافة فاتورة شراء للمنتج:\n\n{product['name']}\n\nالكمية الحالية: {product.get('quantity', 0)}\nالحد الأدنى: {product.get('min_quantity', 0)}")

    def refresh(self):
        try:
            products = db_manager.get_low_stock_products()
            self.table.setRowCount(0)  # امسح كل الصفوف القديمة
            
            if not products:
                # لو مفيش منتجات ناقصة
                self.table.setRowCount(1)
                self.table.setColumnCount(1)
                no_data_item = QTableWidgetItem("لا توجد منتجات ناقصة حالياً ✅")
                no_data_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                no_data_item.setForeground(QColor("#22c55e"))
                self.table.setItem(0, 0, no_data_item)
                self.table.setColumnWidth(0, self.table.width() - 20)
                return
            
            # نرجع الأعمدة 5 تاني
            self.table.setColumnCount(5)
            self.table.setHorizontalHeaderLabels([
                "شراء", "الوحدة", "الكمية", "الاسم", "الكود"
            ])
            
            for i, p in enumerate(products):
                # الكود
                code_item = QTableWidgetItem(p.get("code") or "-")
                code_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 4, code_item)

                # الاسم
                name_item = QTableWidgetItem(p.get("name") or "")
                name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(i, 3, name_item)

                # الكمية
                qty = float(p.get("quantity") or 0)
                min_qty = float(p.get("min_quantity") or 0)
                qty_text = f"{qty:.2f} / {min_qty:.2f}"
                qty_item = QTableWidgetItem(qty_text)
                qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                if qty <= min_qty:
                    qty_item.setForeground(QColor("#ef4444"))
                else:
                    qty_item.setForeground(QColor("#f59e0b"))
                
                self.table.setItem(i, 2, qty_item)

                # الوحدة
                unit_item = QTableWidgetItem(p.get("unit") or "قطعة")
                unit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 1, unit_item)

                # زرار شراء
                buy_btn = QPushButton("🛒 شراء")
                buy_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #dc2626;
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 8px 16px;
                        font-weight: bold;
                        font-size: 13px;
                    }
                    QPushButton:hover { background-color: #b91c1c; }
                """)
                buy_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                buy_btn.clicked.connect(lambda checked, prod=p: self._go_purchase(prod))
                self.table.setCellWidget(i, 0, buy_btn)
            
            for i in range(self.table.rowCount()):
                self.table.setRowHeight(i, 50)
                
        except Exception as e:
            error(self, "خطأ", f"حدث خطأ أثناء تحديث البيانات:\n{str(e)}")