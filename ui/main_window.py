from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QStackedWidget, QScrollArea,
    QFrame, QSizePolicy, QApplication
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QFont, QIcon, QCursor

import os
from datetime import datetime

from utils.helpers import fmt_money, confirm
from utils.styles import DARK_THEME
from database.db_manager import get_current_system


SYSTEM_NAMES  = {1: "System 1", 2: "System 2", 3: "System 3", 4: "System 4"}
SYSTEM_COLORS = {1: "#3b82f6", 2: "#22c55e", 3: "#f59e0b", 4: "#ef4444"}

# Pages accessible by employee role (مديري role can see all)
EMPLOYEE_ALLOWED = {"home", "sales", "purchases", "inventory", "offers", "shortage"}

# All navigation items: (key, label, admin_only)
ALL_NAV = [
    ("home",       "🏠  الرئيسية",          False),
    ("sales",      "📋  المبيعات",           False),
    ("purchases",  "🛒  المشتريات",          False),
    ("inventory",  "📦  المخزن",             False),
    ("offers",     "📄  عروض الأسعار",       False),
    ("shortage",   "⚠   النواقص",            False),
    ("expenses",   "💸  المصروفات",          True),
    ("employees",  "👷  الموظفين",           True),
    ("treasury",   "  الخزنة",             True),
    ("reports",    "📊  التقارير",            True),
    ("settings",   "⚙   الإعدادات",         True),
]

PAGE_TITLES = {
    "home":      "الرئيسية",
    "treasury":  "الخزنة (المالية)",
    "sales":     "المبيعات",
    "purchases": "المشتريات",
    "inventory": "المخزن",
    "expenses":  "المصروفات",
    "employees": "الموظفين",
    "offers":    "عروض الأسعار",
    "reports":   "التقارير",
    "shortage":  "النواقص",
    "settings":  "الإعدادات",
}


class MainWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self.is_admin = user.get("role") == "مدير"
        self.system_id = get_current_system()
        self.setWindowTitle(
            f"EL ASLY  •  {SYSTEM_NAMES.get(self.system_id, '')}  •  نظام الأصلي"
        )
        self.setMinimumSize(1000, 600)
        self.showMaximized()
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        # تطبيق الـ theme على الـ central widget بس مش على الـ QMainWindow
        self._nav_buttons = {}
        self._build_ui()
        self._apply_theme()  # نطبق الـ theme بعد ما نبني الـ UI
        self._setup_screens()
        self._start_clock()
        self._navigate("home")

    # ─────────────────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Content area (right)
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        right_layout.addWidget(self._build_header())
        self.stack = QStackedWidget()
        right_layout.addWidget(self.stack)

        right_widget = QWidget()
        right_widget.setLayout(right_layout)

        root.addWidget(right_widget)
        root.addWidget(self._build_sidebar())

    def _apply_theme(self):
        """تطبيق الـ theme على الـ central widget بس."""
        central = self.centralWidget()
        if central:
            central.setStyleSheet(DARK_THEME)

    # ─── Header ──────────────────────────────────────────────────────
    def _build_header(self):
        header = QWidget()
        header.setFixedHeight(50)
        header.setStyleSheet("""
            QWidget {
                background-color: #080b14;
                border-bottom: 1px solid #1e2333;
            }
        """)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(0)

        # Page title (right side in RTL layout)
        self.page_title_label = QLabel("الرئيسية")
        self.page_title_label.setStyleSheet(
            "color: #e8edf5; font-size: 15px; font-weight: bold; background:transparent;"
        )

        subtitle = QLabel("الأصلي لقطع غيار سيارات النقل الثقيل")
        subtitle.setStyleSheet("color: #3a4060; font-size: 11px; background:transparent; margin-right: 12px;")

        layout.addWidget(subtitle)

        vsep1 = QLabel("|")
        vsep1.setStyleSheet("color: #1e2333; margin: 0 10px; background:transparent;")
        layout.addWidget(vsep1)
        layout.addWidget(self.page_title_label)
        layout.addStretch()

        # Right side info chips
        sys_color = SYSTEM_COLORS.get(self.system_id, "#3b82f6")
        sys_badge = QLabel(f"  {SYSTEM_NAMES.get(self.system_id, '')}  ")
        sys_badge.setStyleSheet(f"""
            QLabel {{
                background-color: {sys_color}20;
                color: {sys_color};
                border: 1px solid {sys_color}50;
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 11px;
                font-weight: bold;
            }}
        """)
        layout.addWidget(sys_badge)

        role_badge = QLabel(f"  {self.current_user.get('role','موظف')}  ")
        role_color = "#f59e0b" if self.is_admin else "#94a3b8"
        role_badge.setStyleSheet(f"""
            QLabel {{
                background-color: {role_color}18;
                color: {role_color};
                border: 1px solid {role_color}40;
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 11px;
                margin-right: 6px;
            }}
        """)
        layout.addWidget(role_badge)

        vsep2 = QLabel("|")
        vsep2.setStyleSheet("color: #1e2333; margin: 0 10px; background:transparent;")
        layout.addWidget(vsep2)

        self.clock_label = QLabel()
        self.clock_label.setStyleSheet(
            "color: #f59e0b; font-size: 11px; font-weight: bold; background:transparent;"
        )
        layout.addWidget(self.clock_label)

        vsep3 = QLabel("|")
        vsep3.setStyleSheet("color: #1e2333; margin: 0 10px; background:transparent;")
        layout.addWidget(vsep3)

        user_lbl = QLabel(f"👤  {self.current_user['username'].upper()}")
        user_lbl.setStyleSheet("color: #c8d4e8; font-size: 12px; font-weight: bold; background:transparent;")
        layout.addWidget(user_lbl)

        return header

    # ─── Sidebar ─────────────────────────────────────────────────────
    def _build_sidebar(self):
        sidebar = QWidget()
        sidebar.setFixedWidth(210)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #080b14;
                border-left: 1px solid #1e2333;
            }
        """)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Logo block
        logo_block = QWidget()
        logo_block.setFixedHeight(100)
        logo_block.setStyleSheet("background-color: #0a0d18; border-bottom: 1px solid #1e2333;")
        logo_layout = QVBoxLayout(logo_block)
        logo_layout.setContentsMargins(12, 10, 12, 10)
        logo_layout.setSpacing(4)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logo.png"
        )
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(
                52, 52, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_label.setPixmap(pix)
        else:
            logo_label.setText("🚛")
            logo_label.setStyleSheet("font-size: 32px;")
        logo_layout.addWidget(logo_label)

        brand = QLabel("EL ASLY")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand.setStyleSheet(
            "color: #f59e0b; font-size: 13px; font-weight: bold; background:transparent;"
        )
        logo_layout.addWidget(brand)
        layout.addWidget(logo_block)

        # ── Nav items
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(8, 8, 8, 8)
        nav_layout.setSpacing(2)

        # Section labels
        sections = {
            "home":      None,
            "sales":     None,
            "purchases": None,
            "inventory": None,
            "offers":    None,
            "shortage":  None,
            "expenses":  "── الإدارة المالية",
            "employees": None,
            "treasury":  None,
            "reports":   "── التقارير والإعدادات",
            "settings":  None,
        }

        for key, label, admin_only in ALL_NAV:
            # Skip admin pages for employees
            if admin_only and not self.is_admin:
                continue

            # Section separator label
            sec_lbl = sections.get(key)
            if sec_lbl:
                lbl = QLabel(sec_lbl)
                lbl.setStyleSheet(
                    "color: #2a3050; font-size: 10px; padding: 8px 8px 2px 8px; background:transparent;"
                )
                lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
                nav_layout.addWidget(lbl)

            btn = QPushButton(label)
            btn.setObjectName("nav_btn")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setFixedHeight(38)
            btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            btn.clicked.connect(lambda checked, k=key: self._navigate(k))
            self._nav_buttons[key] = btn
            nav_layout.addWidget(btn)

        nav_layout.addStretch()
        layout.addWidget(nav_container)

        # ── Logout
        logout_block = QWidget()
        logout_block.setFixedHeight(60)
        logout_block.setStyleSheet("background-color: #0a0d18; border-top: 1px solid #1e2333;")
        lb_layout = QVBoxLayout(logout_block)
        lb_layout.setContentsMargins(12, 8, 12, 8)

        logout_btn = QPushButton("  تسجيل خروج  ⬅")
        logout_btn.setFixedHeight(36)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #ef4444;
                border: 1px solid #3a1a1a;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ef4444;
                color: white;
                border-color: #ef4444;
            }
        """)
        logout_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        logout_btn.clicked.connect(self._logout)
        lb_layout.addWidget(logout_btn)
        layout.addWidget(logout_block)

        return sidebar

    # ─── Screens setup ───────────────────────────────────────────────
    def _setup_screens(self):
        from ui.home_screen      import HomeScreen
        from ui.sales_screen     import SalesScreen
        from ui.purchases_screen import PurchasesScreen
        from ui.inventory_screen import InventoryScreen
        from ui.expenses_screen  import ExpensesScreen
        from ui.employees_screen import EmployeesScreen
        from ui.offers_screen    import OffersScreen
        from ui.reports_screen   import ReportsScreen
        from ui.shortage_screen  import ShortageScreen
        from ui.settings_screen  import SettingsScreen
        from ui.treasury_screen  import TreasuryScreen

        all_screens = {
            "home":      HomeScreen(self.current_user),
            "treasury":  TreasuryScreen(self.current_user),
            "sales":     SalesScreen(self.current_user),
            "purchases": PurchasesScreen(self.current_user),
            "inventory": InventoryScreen(self.current_user),
            "expenses":  ExpensesScreen(self.current_user),
            "employees": EmployeesScreen(self.current_user),
            "offers":    OffersScreen(self.current_user),
            "reports":   ReportsScreen(self.current_user),
            "shortage":  ShortageScreen(self.current_user),
            "settings":  SettingsScreen(self.current_user),
        }

        # Filter screens by role
        self.screens = {}
        for key, screen in all_screens.items():
            is_admin_page = key not in EMPLOYEE_ALLOWED
            if is_admin_page and not self.is_admin:
                continue
            self.screens[key] = screen
            self.stack.addWidget(screen)

    # ─── Navigation ──────────────────────────────────────────────────
    def _navigate(self, key):
        if key not in self.screens:
            return

        for k, btn in self._nav_buttons.items():
            btn.setProperty("active", str(k == key).lower())
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        screen = self.screens[key]
        self.stack.setCurrentWidget(screen)
        if hasattr(screen, "refresh"):
            screen.refresh()
        self.page_title_label.setText(PAGE_TITLES.get(key, ""))

    # ─── Clock ───────────────────────────────────────────────────────
    def _start_clock(self):
        self._update_clock()
        timer = QTimer(self)
        timer.timeout.connect(self._update_clock)
        timer.start(1000)
        self._clock_timer = timer

    def _update_clock(self):
        now = datetime.now()
        self.clock_label.setText(
            now.strftime("%Y-%m-%d  |  %I:%M:%S %p")
        )

    def _logout(self):
        if confirm(self, "تسجيل الخروج", "هل تريد تسجيل الخروج؟"):
            self.close()
            QApplication.quit()