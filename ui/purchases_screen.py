from ui.purchases_invoice_screen import PurchaseInvoiceScreen
from ui.product_edit_screen import ProductEditScreen

# مؤقتاً لحد ما تعمل الملفات الناقصة
try:
    from ui.projects_screen import ProjectsScreen
    from ui.codes_list_screen import CodesListScreen
    from ui.purchase_log_screen import PurchaseLogScreen
    from ui.sales_log_screen import SalesLogScreen
    from ui.supplier_debts_screen import SupplierDebtsScreen
    from ui.purchase_checks_screen import PurchaseChecksScreen
    from ui.electronic_payments_screen import ElectronicPaymentsScreen
except ImportError:
    # لو الملفات مش موجودة، حط None
    ProjectsScreen = None
    CodesListScreen = None
    PurchaseLogScreen = None
    SalesLogScreen = None
    SupplierDebtsScreen = None
    PurchaseChecksScreen = None
    ElectronicPaymentsScreen = None

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout,
    QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox,
    QAbstractItemView, QWidget, QGroupBox, QScrollArea,
    QGridLayout, QFrame, QStackedWidget
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from ui.sales_screen import InvoiceItemsWidget
from database import db_manager
from utils.helpers import fmt_money, today_str, confirm, info, error, arabic_date


class PurchasesDashboard(QWidget):
    """الشاشة الرئيسية للمشتريات - أزرار ملونة."""

    def __init__(self, user, parent=None):
        super().__init__()
        self.user = user
        self.parent_window = parent
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)

        # العنوان
        title = QLabel("إدارة المخازن والمشتريات والمدفوعات")
        title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 24px;
                font-weight: bold;
                background: transparent;
            }
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(30)

        # الأزرار
        buttons_grid = QGridLayout()
        buttons_grid.setSpacing(20)
        buttons_grid.setHorizontalSpacing(20)
        buttons_grid.setVerticalSpacing(20)

        # الصف الأول
        self.btn_purchase_invoice = self._create_button(
            "فاتورة مشتريات\n(وارد مخزن)", "#3b82f6", self._open_purchase_invoice
        )
        self.btn_edit_product = self._create_button(
            "تعديل / حذف منتج", "#f59e0b", self._open_edit_product
        )
        self.btn_projects = self._create_button(
            "إدارة المشاريع", "#14b8a6", self._open_projects
        )
        self.btn_codes = self._create_button(
            "قائمة الأكواد", "#6b7280", self._open_codes
        )

        buttons_grid.addWidget(self.btn_purchase_invoice, 0, 0)
        buttons_grid.addWidget(self.btn_edit_product, 0, 1)
        buttons_grid.addWidget(self.btn_projects, 0, 2)
        buttons_grid.addWidget(self.btn_codes, 0, 3)

        # الصف الثاني
        self.btn_purchase_log = self._create_button(
            "سجل المشتريات\n(الكل)", "#a855f7", self._open_purchase_log
        )
        self.btn_sales_log = self._create_button(
            "سجل المبيعات", "#ea580c", self._open_sales_log
        )

        buttons_grid.addWidget(self.btn_purchase_log, 1, 1)
        buttons_grid.addWidget(self.btn_sales_log, 1, 2)

        # الصف الثالث
        self.btn_supplier_debts = self._create_button(
            "مديونيات المشتريات\n(أجل موردين)", "#dc2626", self._open_supplier_debts
        )
        self.btn_checks = self._create_button(
            "شيكات المشتريات\n(صادرة)", "#9333ea", self._open_checks
        )
        self.btn_electronic = self._create_button(
            "مدفوعات إلكترونية", "#22c55e", self._open_electronic
        )

        buttons_grid.addWidget(self.btn_supplier_debts, 2, 1)
        buttons_grid.addWidget(self.btn_checks, 2, 2)
        buttons_grid.addWidget(self.btn_electronic, 2, 3)

        # توسيط الأزرار
        buttons_grid.setColumnStretch(0, 1)
        buttons_grid.setColumnStretch(4, 1)
        buttons_grid.setRowStretch(3, 1)

        layout.addLayout(buttons_grid)
        layout.addStretch()

    def _create_button(self, text, color, callback):
        btn = QPushButton(text)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                font-size: 15px;
                font-weight: bold;
                border: none;
                border-radius: 12px;
                padding: 25px 20px;
                min-height: 100px;
            }}
            QPushButton:hover {{
                background-color: {color}dd;
                transform: translateY(-2px);
            }}
            QPushButton:pressed {{
                background-color: {color}bb;
            }}
        """)
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn.clicked.connect(callback)
        return btn

    def _open_purchase_invoice(self):
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.purchase_invoice_screen
            )

    def _open_edit_product(self):
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.product_edit_screen
            )

    def _open_projects(self):
        if self.parent_window and hasattr(self.parent_window, 'projects_screen') and self.parent_window.projects_screen:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.projects_screen
            )
        else:
            info(self, "قريباً", "قسم إدارة المشاريع قيد التطوير")

    def _open_codes(self):
        if self.parent_window and hasattr(self.parent_window, 'codes_screen') and self.parent_window.codes_screen:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.codes_screen
            )
        else:
            info(self, "قريباً", "قائمة الأكواد قيد التطوير")

    def _open_purchase_log(self):
        if self.parent_window and hasattr(self.parent_window, 'purchase_log_screen') and self.parent_window.purchase_log_screen:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.purchase_log_screen
            )
        else:
            info(self, "قريباً", "سجل المشتريات قيد التطوير")

    def _open_sales_log(self):
        if self.parent_window and hasattr(self.parent_window, 'sales_log_screen') and self.parent_window.sales_log_screen:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.sales_log_screen
            )
        else:
            info(self, "قريباً", "سجل المبيعات قيد التطوير")

    def _open_supplier_debts(self):
        if self.parent_window and hasattr(self.parent_window, 'supplier_debts_screen') and self.parent_window.supplier_debts_screen:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.supplier_debts_screen
            )
        else:
            info(self, "قريباً", "مديونيات المشتريات قيد التطوير")

    def _open_checks(self):
        if self.parent_window and hasattr(self.parent_window, 'checks_screen') and self.parent_window.checks_screen:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.checks_screen
            )
        else:
            info(self, "قريباً", "شيكات المشتريات قيد التطوير")

    def _open_electronic(self):
        if self.parent_window and hasattr(self.parent_window, 'electronic_payments_screen') and self.parent_window.electronic_payments_screen:
            self.parent_window.sections_stack.setCurrentWidget(
                self.parent_window.electronic_payments_screen
            )
        else:
            info(self, "قريباً", "المدفوعات الإلكترونية قيد التطوير")


class PurchasesScreen(BaseScreen):
    """الشاشة الرئيسية - بتعرض Dashboard."""

    def __init__(self, user):
        super().__init__(user)
        self.current_section = "dashboard"
        
        # عرف الشاشات المتاحة
        self.purchase_invoice_screen = PurchaseInvoiceScreen(self.current_user, parent=self)
        self.product_edit_screen = ProductEditScreen(self.current_user, parent=self)
        
        # الشاشات التانية لو موجودة
        if ProjectsScreen:
            self.projects_screen = ProjectsScreen(self.current_user, parent=self)
        else:
            self.projects_screen = None
            
        if CodesListScreen:
            self.codes_screen = CodesListScreen(self.current_user, parent=self)
        else:
            self.codes_screen = None
            
        if PurchaseLogScreen:
            self.purchase_log_screen = PurchaseLogScreen(self.current_user, parent=self)
        else:
            self.purchase_log_screen = None
            
        if SalesLogScreen:
            self.sales_log_screen = SalesLogScreen(self.current_user, parent=self)
        else:
            self.sales_log_screen = None
            
        if SupplierDebtsScreen:
            self.supplier_debts_screen = SupplierDebtsScreen(self.current_user, parent=self)
        else:
            self.supplier_debts_screen = None
            
        if PurchaseChecksScreen:
            self.checks_screen = PurchaseChecksScreen(self.current_user, parent=self)
        else:
            self.checks_screen = None
            
        if ElectronicPaymentsScreen:
            self.electronic_payments_screen = ElectronicPaymentsScreen(self.current_user, parent=self)
        else:
            self.electronic_payments_screen = None
        
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # الـ stacked widget عشان نبدل بين الشاشات
        self.sections_stack = QStackedWidget()

        # Dashboard
        self.dashboard = PurchasesDashboard(self.current_user, parent=self)
        self.sections_stack.addWidget(self.dashboard)

        # ضيف كل الشاشات المتاحة بالترتيب
        self.sections_stack.addWidget(self.purchase_invoice_screen)
        self.sections_stack.addWidget(self.product_edit_screen)
        
        if self.projects_screen:
            self.sections_stack.addWidget(self.projects_screen)
        else:
            self.sections_stack.addWidget(self._create_placeholder("إدارة المشاريع"))
            
        if self.codes_screen:
            self.sections_stack.addWidget(self.codes_screen)
        else:
            self.sections_stack.addWidget(self._create_placeholder("قائمة الأكواد"))
            
        if self.purchase_log_screen:
            self.sections_stack.addWidget(self.purchase_log_screen)
        else:
            self.sections_stack.addWidget(self._create_placeholder("سجل المشتريات"))
            
        if self.sales_log_screen:
            self.sections_stack.addWidget(self.sales_log_screen)
        else:
            self.sections_stack.addWidget(self._create_placeholder("سجل المبيعات"))
            
        if self.supplier_debts_screen:
            self.sections_stack.addWidget(self.supplier_debts_screen)
        else:
            self.sections_stack.addWidget(self._create_placeholder("مديونيات الموردين"))
            
        if self.checks_screen:
            self.sections_stack.addWidget(self.checks_screen)
        else:
            self.sections_stack.addWidget(self._create_placeholder("شيكات المشتريات"))
            
        if self.electronic_payments_screen:
            self.sections_stack.addWidget(self.electronic_payments_screen)
        else:
            self.sections_stack.addWidget(self._create_placeholder("المدفوعات الإلكترونية"))

        layout.addWidget(self.sections_stack)

    def _create_placeholder(self, title):
        """إنشاء شاشة placeholder مؤقتة."""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # زر رجوع
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.clicked.connect(lambda: self.sections_stack.setCurrentIndex(0))
        layout.addWidget(back_btn)

        # عنوان
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #f59e0b; font-size: 20px; font-weight: bold;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_lbl)

        layout.addStretch()

        # رسالة
        msg = QLabel("هتتعدل قريباً ")
        msg.setStyleSheet("color: #94a3b8; font-size: 16px;")
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(msg)
        layout.addStretch()

        return widget

    def _navigate_to_section(self, section_name):
        """التنقل بين الأقسام."""
        sections_map = {
            "dashboard": 0,
            "purchase_invoice": 1,
            "edit_product": 2,
            "projects": 3,
            "codes_list": 4,
            "purchase_log": 5,
            "sales_log": 6,
            "supplier_debts": 7,
            "checks": 8,
            "electronic_payments": 9,
        }

        index = sections_map.get(section_name, 0)
        self.sections_stack.setCurrentIndex(index)
        self.current_section = section_name

    def refresh(self):
        """تحديث البيانات."""
        pass


# ─── Alias for backward compatibility ───────────────────────────────
InvoiceItemsWidget = PurchasesScreen