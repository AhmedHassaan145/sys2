from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QWidget, QComboBox, QGridLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
import os

from database import db_manager
from database.db_manager import set_current_system
from utils.helpers import error


SYSTEMS = [
    (1, "System 1", "#007bff"),
    (2, "System 2", "#28a745"),
    (3, "System 3", "#e8a020"),
    (4, "System 4", "#dc3545"),
]


class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.logged_user = None
        self.selected_system = 1
        self._build_ui()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self._drag_pos = None

    def _build_ui(self):
        self.setWindowTitle("تسجيل الدخول - EL ASLY")
        self.setFixedSize(520, 620)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Custom title bar
        title_bar = QWidget()
        title_bar.setObjectName("login_titlebar")
        title_bar.setFixedHeight(40)
        title_bar.setStyleSheet("""
            QWidget#login_titlebar {
                background-color: #0a0e1a;
                border-bottom: 1px solid #1e2535;
            }
        """)
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(12, 0, 12, 0)
        tb_title = QLabel("EL ASLY SYSTEM")
        tb_title.setStyleSheet("color: #e8a020; font-weight: bold; font-size: 13px;")
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #666; border: none; font-size: 14px;
            }
            QPushButton:hover { background: #cc0000; color: white; border-radius: 4px; }
        """)
        close_btn.clicked.connect(self.reject)
        tb_layout.addWidget(tb_title)
        tb_layout.addStretch()
        tb_layout.addWidget(close_btn)
        root.addWidget(title_bar)

        # Main content
        content = QVBoxLayout()
        content.setContentsMargins(36, 24, 36, 24)
        content.setSpacing(16)

        # Logo
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logo.png")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio,
                                             Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pix)
        else:
            logo_label.setText("🚛")
            logo_label.setStyleSheet("font-size: 50px;")
        content.addWidget(logo_label)

        # System name
        sys_name = QLabel("نظام الأصلي")
        sys_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sys_name.setStyleSheet("color: #e8a020; font-size: 22px; font-weight: bold;")
        content.addWidget(sys_name)

        sys_sub = QLabel("لقطع غيار سيارات النقل الثقيل")
        sys_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sys_sub.setStyleSheet("color: #666; font-size: 12px;")
        content.addWidget(sys_sub)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1e2535;")
        content.addWidget(sep)

        # System selection
        sys_label = QLabel("اختر النظام:")
        sys_label.setStyleSheet("color: #c0c8d8; font-size: 14px; font-weight: bold;")
        content.addWidget(sys_label)

        systems_grid = QGridLayout()
        systems_grid.setSpacing(8)
        self._sys_buttons = {}
        for idx, (sys_id, sys_name_text, color) in enumerate(SYSTEMS):
            btn = QPushButton(sys_name_text)
            btn.setFixedHeight(48)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: #1a2030;
                    color: {color};
                    border: 2px solid #2a3040;
                    border-radius: 8px;
                    font-size: 14px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    border-color: {color};
                    background-color: #1e2535;
                }}
                QPushButton:checked {{
                    background-color: {color};
                    color: white;
                    border-color: {color};
                }}
            """)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, sid=sys_id: self._select_system(sid))
            self._sys_buttons[sys_id] = btn
            systems_grid.addWidget(btn, idx // 2, idx % 2)
        content.addLayout(systems_grid)
        self._select_system(1)

        # Separator
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setStyleSheet("color: #1e2535;")
        content.addWidget(sep2)

        # Username
        user_label = QLabel("اسم المستخدم:")
        user_label.setStyleSheet("color: #c0c8d8; font-size: 13px;")
        content.addWidget(user_label)

        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("أدخل اسم المستخدم")
        self.username_edit.setFixedHeight(38)
        self.username_edit.setText("admin")
        content.addWidget(self.username_edit)

        # Password
        pass_label = QLabel("كلمة المرور:")
        pass_label.setStyleSheet("color: #c0c8d8; font-size: 13px;")
        content.addWidget(pass_label)

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("أدخل كلمة المرور")
        self.password_edit.setFixedHeight(38)
        self.password_edit.returnPressed.connect(self._do_login)
        content.addWidget(self.password_edit)

        # Login button
        login_btn = QPushButton("تسجيل الدخول")
        login_btn.setFixedHeight(42)
        login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #218838; }
            QPushButton:pressed { background-color: #1e7e34; }
        """)
        login_btn.clicked.connect(self._do_login)
        content.addWidget(login_btn)

        content.addStretch()

        # Version
        ver_label = QLabel("الإصدار 2.0 - EL ASLY SYSTEM")
        ver_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver_label.setStyleSheet("color: #444; font-size: 11px;")
        content.addWidget(ver_label)

        wrapper = QWidget()
        wrapper.setStyleSheet("background-color: #0f1420;")
        wrapper.setLayout(content)
        root.addWidget(wrapper)

    def _select_system(self, sys_id):
        self.selected_system = sys_id
        for sid, btn in self._sys_buttons.items():
            btn.setChecked(sid == sys_id)

    def _do_login(self):
        username = self.username_edit.text().strip()
        password = self.password_edit.text().strip()
        if not username or not password:
            error(self, "خطأ", "يرجى إدخال اسم المستخدم وكلمة المرور")
            return
        set_current_system(self.selected_system)
        user = db_manager.authenticate_user(username, password)
        if user:
            self.logged_user = user
            self.accept()
        else:
            error(self, "خطأ في تسجيل الدخول", "اسم المستخدم أو كلمة المرور غير صحيحة")
            self.password_edit.clear()
            self.password_edit.setFocus()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
