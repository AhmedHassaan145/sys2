import os

from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout,
    QLineEdit, QComboBox, QAbstractItemView, QWidget, QGridLayout,
    QFileDialog, QFrame, QCheckBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen
from database import db_manager
from database.db_manager import BACKUP_DIR, DB_PATH
from utils.helpers import confirm, info, error, warn


class UsersManagementDialog(QDialog):
    def __init__(self, parent, current_user):
        super().__init__(parent)
        self.current_user = current_user
        self.setWindowTitle("إدارة المستخدمين والصلاحيات")
        self.setMinimumSize(700, 480)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()
        self._load_users()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel("إدارة المستخدمين والصلاحيات")
        title.setStyleSheet("color: #f59e0b; font-size: 17px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Add user row
        add_row = QHBoxLayout()
        add_row.setSpacing(8)

        self.new_username = QLineEdit()
        self.new_username.setPlaceholderText("اسم المستخدم الجديد")
        self.new_username.setFixedWidth(160)

        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("كلمة المرور")
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password.setFixedWidth(140)

        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText("كلمة المرور")
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setFixedWidth(140)

        self.role_combo = QComboBox()
        self.role_combo.addItems(["موظف", "مدير"])
        self.role_combo.setFixedWidth(100)

        add_btn = QPushButton("+ إضافة المستخدم")
        add_btn.setObjectName("btn_green")
        add_btn.setFixedHeight(34)
        add_btn.clicked.connect(self._add_user)

        role_label = QLabel("الصلاحية:")
        role_label.setStyleSheet("color:#94a3b8;")

        add_row.addWidget(add_btn)
        add_row.addWidget(self.role_combo)
        add_row.addWidget(role_label)
        add_row.addWidget(self.confirm_password)
        add_row.addWidget(QLabel("تأكيد:"))
        add_row.addWidget(self.new_password)
        add_row.addWidget(QLabel("كلمة المرور:"))
        add_row.addWidget(self.new_username)
        add_row.addWidget(QLabel("اسم المستخدم:"))
        layout.addLayout(add_row)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1a1d28;")
        layout.addWidget(sep)

        # Users table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["", "ID", "اسم المستخدم", "الصلاحية", ])
        self.table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["إجراء", "الصلاحية", "اسم المستخدم", "ID", ""])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(36)
        hdr = self.table.horizontalHeader()
        hdr.setMinimumHeight(38)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.table)

        close_btn = QPushButton("إغلاق")
        close_btn.setObjectName("btn_red")
        close_btn.clicked.connect(self.reject)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignLeft)

    def _load_users(self):
        users = db_manager.get_all_users()
        self.table.setRowCount(len(users))
        for i, u in enumerate(users):
            checkbox = QCheckBox()
            self.table.setCellWidget(i, 4, checkbox)

            id_item = QTableWidgetItem(str(u["id"]))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, id_item)

            name_item = QTableWidgetItem(u["username"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 2, name_item)

            role_item = QTableWidgetItem(u["role"])
            role_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, role_item)

            del_btn = QPushButton("حذف ✕")
            del_btn.setObjectName("btn_red")
            del_btn.setFixedHeight(28)
            if u["username"] == "admin":
                del_btn.setEnabled(False)
            del_btn.clicked.connect(lambda _, uid=u["id"]: self._delete_user(uid))
            self.table.setCellWidget(i, 0, del_btn)

    def _add_user(self):
        username = self.new_username.text().strip()
        password = self.new_password.text().strip()
        confirm_pw = self.confirm_password.text().strip()
        role = self.role_combo.currentText()

        if not username or not password:
            error(self, "خطأ", "يرجى إدخال اسم المستخدم وكلمة المرور")
            return
        if password != confirm_pw:
            error(self, "خطأ", "كلمتا المرور غير متطابقتين")
            return

        ok = db_manager.add_user(username, password, role)
        if ok:
            info(self, "تم", f"تم إضافة المستخدم {username} بنجاح")
            self.new_username.clear()
            self.new_password.clear()
            self.confirm_password.clear()
            self._load_users()
        else:
            error(self, "خطأ", "اسم المستخدم موجود مسبقاً")

    def _delete_user(self, uid):
        if confirm(self, "تأكيد الحذف", "هل تريد حذف هذا المستخدم؟"):
            db_manager.delete_user(uid)
            self._load_users()


class SettingsScreen(BaseScreen):
    def __init__(self, user):
        super().__init__(user)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        title = QLabel("⚙ الإعدادات العامة للنظام")
        title.setStyleSheet("color: #f59e0b; font-size: 18px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(self.make_separator())

        # Grid of 4 cards
        grid = QGridLayout()
        grid.setSpacing(20)
        grid.setContentsMargins(40, 20, 40, 20)

        # Backup card
        backup_btn = self._make_settings_card(
            "💾 نسخة احتياطية",
            "إنشاء نسخة احتياطية من قاعدة البيانات",
            "#22c55e"
        )
        backup_btn.clicked.connect(self._do_backup)

        # Users card
        users_btn = self._make_settings_card(
            "👤 إدارة المستخدمين",
            "إضافة وحذف المستخدمين وإدارة الصلاحيات",
            "#3b82f6"
        )
        users_btn.clicked.connect(self._manage_users)

        # Factory reset card
        reset_btn = self._make_settings_card(
            "🔴 ضبط المصنع",
            "حذف جميع البيانات وإعادة تهيئة النظام",
            "#ef4444"
        )
        reset_btn.clicked.connect(self._factory_reset)

        # Restore card
        restore_btn = self._make_settings_card(
            "📂 استعادة نسخة",
            "استعادة قاعدة البيانات من نسخة احتياطية",
            "#f59e0b"
        )
        restore_btn.clicked.connect(self._do_restore)

        grid.addWidget(backup_btn, 0, 0)
        grid.addWidget(users_btn, 0, 1)
        grid.addWidget(reset_btn, 1, 0)
        grid.addWidget(restore_btn, 1, 1)

        layout.addLayout(grid)
        layout.addStretch()

        # DB info
        info_frame = QWidget()
        info_frame.setObjectName("card")
        info_frame.setStyleSheet(
            "QWidget#card{background:#161820;border-radius:10px;border:1px solid #1a1d28;}"
        )
        info_layout = QHBoxLayout(info_frame)
        db_label = QLabel(f"قاعدة البيانات: {DB_PATH}")
        db_label.setStyleSheet("color: #555; font-size: 11px;")
        backup_label = QLabel(f"مجلد النسخ الاحتياطية: {BACKUP_DIR}")
        backup_label.setStyleSheet("color: #555; font-size: 11px;")
        info_layout.addWidget(backup_label)
        info_layout.addStretch()
        info_layout.addWidget(db_label)
        layout.addWidget(info_frame)

    def _make_settings_card(self, title, subtitle, color):
        btn = QPushButton()
        btn.setMinimumSize(220, 130)
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                text-align: center;
            }}
            QPushButton:hover {{
                background-color: {self._darken(color)};
            }}
            QPushButton:pressed {{
                background-color: {self._darken(color)};
            }}
        """)
        btn.setText(f"{title}\n\n{subtitle}")
        return btn

    def _darken(self, color):
        color_map = {
            "#22c55e": "#16a34a",
            "#3b82f6": "#2563eb",
            "#ef4444": "#dc2626",
            "#f59e0b": "#d97706",
        }
        return color_map.get(color, color)

    def _do_backup(self):
        if confirm(self, "نسخ احتياطي", "هل تريد إنشاء نسخة احتياطية لقاعدة البيانات الآن؟"):
            backup_path = db_manager.create_backup()
            info(self, "تم", f"تم إنشاء النسخة الاحتياطية بنجاح:\n{backup_path}")

    def _do_restore(self):
        if not confirm(self, "تحذير هام",
                       "هل أنت متأكد أنك تريد استعادة نسخة قديمة؟\nسيتم مسح البيانات الحالية واستبدالها."):
            return

        admin_pw = db_manager.get_admin_password()
        pw_dialog = PasswordDialog(self, "تأكيد هوية",
                                   "تحذير: هذه منطقة خطرة.\nأدخل كلمة مرور المدير للمتابعة:")
        if pw_dialog.exec() != QDialog.DialogCode.Accepted:
            return
        if pw_dialog.get_password() != admin_pw:
            error(self, "خطأ", "كلمة المرور غير صحيحة")
            return

        backup_path, _ = QFileDialog.getOpenFileName(
            self, "اختر ملف النسخة الاحتياطية", BACKUP_DIR,
            "Database Files (*.db);;All Files (*)"
        )
        if not backup_path:
            return

        try:
            db_manager.restore_backup(backup_path)
            info(self, "تم", "تمت استعادة قاعدة البيانات بنجاح.\nيرجى إعادة تشغيل البرنامج.")
        except Exception as e:
            error(self, "خطأ", f"فشلت الاستعادة: {e}")

    def _factory_reset(self):
        if not confirm(self, "تحذير", "هل تريد حذف جميع البيانات وإعادة تهيئة النظام؟\nلا يمكن التراجع عن هذا الإجراء!"):
            return

        admin_pw = db_manager.get_admin_password()
        pw_dialog = PasswordDialog(self, "تأكيد هوية",
                                   "تحذير: هذه منطقة خطرة.\nأدخل كلمة مرور المدير للمتابعة:")
        if pw_dialog.exec() != QDialog.DialogCode.Accepted:
            return
        if pw_dialog.get_password() != admin_pw:
            error(self, "خطأ", "كلمة المرور غير صحيحة")
            return

        db_manager.factory_reset()
        info(self, "تم", "تم ضبط المصنع وحذف جميع البيانات بنجاح.")

    def _manage_users(self):
        dlg = UsersManagementDialog(self, self.current_user)
        dlg.exec()

    def refresh(self):
        pass


class PasswordDialog(QDialog):
    def __init__(self, parent, title, message):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(380, 200)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        msg_label = QLabel(f"⚠ {message}")
        msg_label.setStyleSheet("color: #fbbf24; font-size: 13px;")
        msg_label.setWordWrap(True)
        layout.addWidget(msg_label)

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("كلمة المرور")
        self.password_edit.returnPressed.connect(self.accept)
        layout.addWidget(self.password_edit)

        btns = QHBoxLayout()
        ok_btn = QPushButton("OK")
        ok_btn.setObjectName("btn_orange")
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("btn_orange")
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def get_password(self):
        return self.password_edit.text()
