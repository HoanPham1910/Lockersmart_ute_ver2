from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox,
    QHBoxLayout, QLineEdit, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
import json
import os
from locker_opener import open_locker 
PASSWORD_FILE = "user_passwords.json"

# Overlay nhập password
class PasswordOverlay(QWidget):
    verified = pyqtSignal()  # phát tín hiệu khi pass đúng

    def __init__(self, parent, focus_callback=None):
        super().__init__(parent)
        self.focus_callback = focus_callback

        self.setGeometry(parent.rect())
        self.setStyleSheet("background-color: rgba(0,0,0,150);")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        box = QFrame()
        box.setFixedSize(500, 250)
        box.setStyleSheet("QFrame { background-color: white; border-radius: 20px; }")
        box_layout = QVBoxLayout(box)
        box_layout.setSpacing(20)

        title = QLabel("🔑 Nhập mật khẩu")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:26px; font-weight:bold;")
        box_layout.addWidget(title)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Nhập mật khẩu...")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("font-size:22px; padding:10px; border-radius:8px; border:2px solid #ced4da;")
        self.password_input.setFocus()
        if self.focus_callback:
            self.focus_callback(self.password_input)
        box_layout.addWidget(self.password_input)

        # Buttons
        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Hủy")
        cancel_btn.setStyleSheet("font-size:20px; background-color:#6c757d; color:white; border-radius:8px;")
        cancel_btn.clicked.connect(self.close)

        confirm_btn = QPushButton("Xác nhận")
        confirm_btn.setStyleSheet("font-size:20px; background-color:#198754; color:white; border-radius:8px;")
        confirm_btn.clicked.connect(self.verify_password)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(confirm_btn)
        box_layout.addLayout(btn_layout)

        layout.addWidget(box)

    def verify_password(self):
        password = self.password_input.text().strip()

        if not password:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu không được để trống.")
            return

        if not os.path.exists(PASSWORD_FILE):
            QMessageBox.critical(self, "Lỗi", "Chưa có dữ liệu người dùng.")
            return

        with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Kiểm tra password có tồn tại trong file không
        match_found = any(info.get("password") == password for info in data.values())

        if match_found:
            QMessageBox.information(self, "Thành công", "✅ Mật khẩu đúng, đăng nhập thành công!")
            self.verified.emit()
            self.close()
        else:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu không đúng.")


# Màn hình chọn phương thức đăng nhập
class UserAuthMethodSelect(QWidget):
    input_focused = pyqtSignal(object)  # để bàn phím ảo nhận input

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(100, 100, 100, 100)
        outer_layout.setSpacing(60)
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel("CHỌN PHƯƠNG THỨC ĐĂNG NHẬP")
        title_label.setStyleSheet("font-size:36px; font-weight:bold; color:#001F8B;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout.addWidget(title_label)

        button_style = """
            QPushButton { font-size:28px; font-weight:bold; border-radius:20px; padding:20px 40px; background-color:#007BFF; color:white;}
            QPushButton:hover { background-color:#0056b3; }
            QPushButton:pressed { background-color:#004494; }
        """
        back_button_style = """
            QPushButton { font-size:28px; font-weight:bold; border-radius:20px; padding:20px 40px; background-color:#6c757d; color:white;}
            QPushButton:hover { background-color:#5a6268; }
        """

        # Các nút chọn phương thức
        btn_row = QHBoxLayout()
        btn_row.setSpacing(80)
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.otp_btn = QPushButton("OTP")
        self.otp_btn.setFixedSize(400,150)
        self.otp_btn.setStyleSheet(button_style)
        self.otp_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(3))
        btn_row.addWidget(self.otp_btn)

        self.rfid_btn = QPushButton("Thẻ RFID")
        self.rfid_btn.setFixedSize(400,150)
        self.rfid_btn.setStyleSheet(button_style)
        self.rfid_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(4))
        btn_row.addWidget(self.rfid_btn)

        self.fingerprint_btn = QPushButton("Vân Tay")
        self.fingerprint_btn.setFixedSize(400,150)
        self.fingerprint_btn.setStyleSheet(button_style)
        self.fingerprint_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(13))
        btn_row.addWidget(self.fingerprint_btn)

        outer_layout.addLayout(btn_row)

        # ✅ Nút nhập password trực tiếp
        self.password_btn = QPushButton("Nhập mật khẩu")
        self.password_btn.setFixedSize(400,150)
        self.password_btn.setStyleSheet(button_style)
        self.password_btn.clicked.connect(self.show_password_overlay)
        outer_layout.addWidget(self.password_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # Nút quay lại
        back_btn = QPushButton("⬅ Quay lại")
        back_btn.setFixedSize(400,150)
        back_btn.setStyleSheet(back_button_style)
        back_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(14))
        outer_layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(outer_layout)

    def show_password_overlay(self):
        self.overlay = PasswordOverlay(self, self.input_focused.emit)
        self.overlay.verified.connect(self.on_password_verified)
        self.overlay.show()

    def on_password_verified(self):
        password = self.overlay.password_input.text().strip()

        # Đọc dữ liệu người dùng
        if not os.path.exists(PASSWORD_FILE):
            QMessageBox.critical(self, "Lỗi", "Chưa có dữ liệu người dùng.")
            return

        with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Tìm user có password trùng khớp
        user_info = None
        for info in data.values():
            if info.get("password") == password:
                user_info = info
                break

        if not user_info:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu không đúng.")
            return

        locker_id = user_info.get("locker_id")
        if not locker_id:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy locker của người dùng.")
            return
        
        QMessageBox.information(self, "Thành công", f"✅ Đăng nhập thành công! Mở locker #{locker_id}")
        open_locker(locker_id)
        self.stacked_widget.setCurrentIndex(0)  # chuyển trang tiếp theo

