from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
import json
import hashlib

class AdminPassword(QWidget):
    input_focused = pyqtSignal(object)  # 👉 dùng cho bàn phím ảo

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(60, 40, 60, 40) # Tăng lề trên và dưới
        outer_layout.setSpacing(40) # Tăng khoảng cách giữa các widget
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        # Thêm một stretch ở đầu để đẩy nội dung xuống
        outer_layout.addStretch(1)
        # Tiêu đề
        self.label_title = QLabel("🔐 Admin Login")
        self.label_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_title.setStyleSheet("font-size: 36px; font-weight: bold; color: #001F8B;")
        outer_layout.addWidget(self.label_title)

        # Ô nhập mật khẩu
        self.pw_input = QLineEdit()
        self.pw_input.setFixedSize(400, 70) # Tăng kích thước ô nhập
        self.pw_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pw_input.setPlaceholderText("••••••••••")
        self.pw_input.setStyleSheet("font-size: 24px; padding: 8px;")
        self.pw_input.focusInEvent = self.emit_focus_event
        outer_layout.addWidget(self.pw_input, alignment=Qt.AlignmentFlag.AlignCenter)

        # Style nút
        back_button_style = """
            QPushButton {
                font-size: 23px;
                font-weight: bold;
                border-radius: 20px;
                padding: 10px 20px;
                background-color: #6c757d;
                color: white;
                border: 5px solid #5a6268;
                border-bottom: 10px solid #343a40;
            }
            QPushButton:hover {
                background-color: #7a8288;
                border-bottom: 4px solid #5a6268;
            }
            QPushButton:pressed {
                background-color: #5a6268;
                border-bottom: 2px solid #343a40;
                padding-top: 17px;
            }
        """

        button_row = QHBoxLayout()
        button_row.setSpacing(40)
        button_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(90, 90)
        self.back_btn.setStyleSheet(back_button_style)
        self.back_btn.clicked.connect(self.goto_back)
        button_row.addWidget(self.back_btn)

        self.check_btn = QPushButton("Tiếp theo")
        self.check_btn.setFixedSize(90, 90)
        self.check_btn.setStyleSheet(back_button_style)
        self.check_btn.clicked.connect(self.verify_password)
        button_row.addWidget(self.check_btn)

        outer_layout.addLayout(button_row)
        outer_layout.addStretch(1)  # 👉 chỉ stretch phía dưới để đẩy giao diện lên

        self.setLayout(outer_layout)

    def emit_focus_event(self, event):
        self.input_focused.emit(self.pw_input)
        QLineEdit.focusInEvent(self.pw_input, event)

    def verify_password(self):
        pw = self.pw_input.text().strip()
        if not pw:
            QMessageBox.warning(self, "Thiếu mật khẩu", "Vui lòng nhập mật khẩu admin.")
            return

        try:
            with open("admin_config.json", "r") as f:
                data = json.load(f)
            hashed_input = hashlib.md5(pw.encode()).hexdigest()
            expected_hash = data.get("admin_password_hash", "")
            if hashed_input == expected_hash:
                self.stacked_widget.setCurrentIndex(6)
            else:
                QMessageBox.critical(self, "Sai mật khẩu", "Bạn không có quyền truy cập.")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi kiểm tra mật khẩu admin:\n{e}")

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(0)

    def clear_all_fields(self):
        self.pw_input.clear()