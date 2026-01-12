from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QLineEdit, QPushButton, QHBoxLayout
)
from PyQt6.QtCore import Qt

class AdminChangePassword(QWidget):
    def __init__(self, stack):
        super().__init__()
        self.stack = stack
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.setSpacing(25)

        title = QLabel("🔒 ĐỔI MẬT KHẨU ADMIN")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: navy;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.old_password = QLineEdit()
        self.old_password.setPlaceholderText("Nhập mật khẩu cũ")
        self.old_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.style_line_edit(self.old_password)

        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("Nhập mật khẩu mới")
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.style_line_edit(self.new_password)

        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText("Xác nhận mật khẩu mới")
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.style_line_edit(self.confirm_password)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)
        form_layout.addWidget(self.old_password)
        form_layout.addWidget(self.new_password)
        form_layout.addWidget(self.confirm_password)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)

        self.back_button = QPushButton("⬅️ Quay lại")
        self.back_button.setFixedSize(180, 50)
        self.back_button.setStyleSheet("""
            QPushButton {
                background-color: #6c757d; color: white; font-weight: bold; border-radius: 10px; font-size: 16px;
            }
            QPushButton:hover { background-color: #5a6268; }
        """)
        self.back_button.clicked.connect(self.go_back)

        self.change_button = QPushButton("Đổi mật khẩu")
        self.change_button.setFixedSize(180, 50)
        self.change_button.setStyleSheet("""
            QPushButton {
                background-color: #007BFF; color: white; font-weight: bold; border-radius: 10px; font-size: 16px;
            }
            QPushButton:hover { background-color: #0056b3; }
        """)
        self.change_button.clicked.connect(self.change_password)

        button_layout.addWidget(self.back_button)
        button_layout.addWidget(self.change_button)

        main_layout.addWidget(title)
        main_layout.addLayout(form_layout)
        main_layout.addLayout(button_layout)

        self.setLayout(main_layout)

    def style_line_edit(self, widget):
        widget.setFixedSize(400, 50)
        widget.setStyleSheet("""
            QLineEdit {
                font-size: 16px; border: 1px solid #ccc; border-radius: 8px; padding: 8px;
            }
        """)

    def go_back(self):
        self.stack.setCurrentIndex(0)

    def change_password(self):
        # Phần xử lý đổi mật khẩu bạn giữ nguyên như cũ.
        pass