# admin_locker_select_with_overlay.py
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QGridLayout, QPushButton,
    QHBoxLayout, QLineEdit, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from datetime import datetime
import sqlite3, json, os

DB_PATH = "locker_system.db"
PASSWORD_FILE = "user_passwords.json"

# ================= DATABASE =================
def get_all_lockers():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT locker_id, status FROM lockers ORDER BY locker_id")
    data = cursor.fetchall()
    conn.close()
    return data

def assign_locker_to_user(email, locker_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("UPDATE users SET locker_id = ? WHERE email = ?", (locker_id, email))
    cursor.execute("UPDATE lockers SET status='in_use', assigned_to=?, last_update=? WHERE locker_id=?",
                   (email, now, locker_id))
    conn.commit()
    conn.close()

# ================= JSON PASSWORD =================
def load_password_data():
    if not os.path.exists(PASSWORD_FILE):
        return {}
    with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_password_data(data):
    with open(PASSWORD_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def save_user_password(email, locker_id, password):
    data = load_password_data()
    data[email] = {"locker_id": locker_id, "password": password,
                   "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    save_password_data(data)

# ================= PASSWORD OVERLAY =================
class PasswordOverlay(QWidget):
    def __init__(self, parent, confirm_callback, focus_callback):
        super().__init__(parent)
        self.confirm_callback = confirm_callback
        self.focus_callback = focus_callback

        self.setGeometry(parent.rect())
        self.setStyleSheet("background-color: rgba(0,0,0,150);")

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Box chính
        box = QFrame()
        box.setFixedSize(500, 300)
        box.setStyleSheet("""
            QFrame { background-color: white; border-radius: 20px; }
        """)
        box_layout = QVBoxLayout(box)
        box_layout.setSpacing(25)

        title = QLabel("🔐 Tạo mật khẩu cho tủ")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold;")

        # Input password
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Nhập mật khẩu...")
        self.password_input.setStyleSheet("""
            QLineEdit {
                font-size: 22px;
                padding: 12px;
                border-radius: 10px;
                border: 2px solid #ced4da;
            }
        """)

        # Focus và báo keyboard
        self.password_input.setFocus()
        self.focus_callback(self.password_input)

        # Buttons
        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Hủy")
        cancel_btn.setFixedHeight(60)
        cancel_btn.setStyleSheet("""
            QPushButton { font-size:22px; background-color:#6c757d; color:white; border-radius:10px;}
        """)
        cancel_btn.clicked.connect(self.close)

        confirm_btn = QPushButton("Xác nhận")
        confirm_btn.setFixedHeight(60)
        confirm_btn.setStyleSheet("""
            QPushButton { font-size:22px; background-color:#198754; color:white; border-radius:10px;}
        """)
        confirm_btn.clicked.connect(self.confirm)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(confirm_btn)

        box_layout.addWidget(title)
        box_layout.addWidget(self.password_input)
        box_layout.addLayout(btn_layout)
        main_layout.addWidget(box)

    def confirm(self):
        password = self.password_input.text().strip()
        if not password:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu không được để trống.")
            return
        self.confirm_callback(password)
        self.close()

# ================= ADMIN LOCKER SELECT =================
class AdminLockerSelect(QWidget):
    input_focused = pyqtSignal(object)  # signal cho bàn phím ảo

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.selected_locker_id = None
        self.setup_ui()
        self.showFullScreen()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Chọn ngăn tủ cho người dùng")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:48px; font-weight:bold;")
        subtitle = QLabel("🟥: đang sử dụng     🟩: còn trống")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("font-size:32px; color:gray;")

        self.grid = QGridLayout()
        self.grid.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.grid.setSpacing(20)

        back_btn = QPushButton("Quay lại")
        back_btn.setFixedSize(250,100)
        back_btn.clicked.connect(self.goto_back)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(self.grid)
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.refresh_locker_status()

    def refresh_locker_status(self):
        # Xóa cũ
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w:
                w.deleteLater()

        for i, (locker_id, status) in enumerate(get_all_lockers()):
            btn = QPushButton(f"Tủ {locker_id}")
            btn.setFixedSize(200,100)
            btn.setEnabled(status=="available")
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {"green" if status=="available" else "red"};
                    color:white; font-size:28px; border-radius:20px;
                }}
            """)
            btn.clicked.connect(lambda _, lid=locker_id: self.open_password_overlay(lid))
            self.grid.addWidget(btn, i//5, i%5)

    def open_password_overlay(self, locker_id):
        self.selected_locker_id = locker_id
        self.overlay = PasswordOverlay(
            self,
            self.on_password_confirmed,
            self.emit_input_focus
        )
        self.overlay.show()

    def emit_input_focus(self, widget):
        self.input_focused.emit(widget)  # báo cho CustomKeyboard

    def on_password_confirmed(self, password):
        email = getattr(self.stacked_widget, "new_user_info", {}).get("email")
        if not email:
            QMessageBox.critical(self, "Lỗi", "Không tìm thấy email.")
            return
        assign_locker_to_user(email, self.selected_locker_id)
        save_user_password(email, self.selected_locker_id, password)
        QMessageBox.information(self, "Thành công", f"✅ Đã gán tủ {self.selected_locker_id}")
        self.refresh_locker_status()

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(6)
