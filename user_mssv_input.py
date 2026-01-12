from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox,
    QHBoxLayout, QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import Qt
from user_manager import get_email_by_mssv
from custom_line_edit import CustomLineEdit

class UserMSSVInput(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.mssv_valid = False
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 5, 0, 0)
        outer_layout.setSpacing(1)
        outer_layout.addStretch(1)
        inner_layout = QVBoxLayout()
        inner_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        inner_layout.setSpacing(1)
        inner_layout.addStretch(1)
        self.label = QLabel("Nhập MSSV")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("font-size: 36px; font-weight: bold;")

        self.mssv_input = CustomLineEdit()
        self.mssv_input.setPlaceholderText("VD: 2012345")
        self.mssv_input.setFixedHeight(60)
        self.mssv_input.setFixedWidth(500)
        self.mssv_input.setStyleSheet("font-size: 24px;")
        self.mssv_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mssv_input.focused.connect(
            lambda widget: (
                self.stacked_widget.keyboard.set_target_input(widget),
                self.stacked_widget.keyboard.show()
            )
        )   

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 20px;")

        self.verify_btn = QPushButton("Xác nhận")
        self.verify_btn.setFixedSize(250, 60)
        self.verify_btn.setStyleSheet("""
            QPushButton {
                font-size: 28px;
                font-weight: bold;
                border-radius: 15px;
                padding: 20px 40px;
                background-color: #007BFF;
                color: white;
                border: 4px solid #0056b3;
                border-bottom: 8px solid #004494;
            }
            QPushButton:hover {
                background-color: #339CFF;
                border-bottom: 8px solid #004494;
            }
            QPushButton:pressed {
                background-color: #0056b3;
                border-bottom: 4px solid #004494;
                padding-top: 24px;
            }
        """)
        self.verify_btn.clicked.connect(self.validate_mssv)

        bottom_button_layout = QHBoxLayout()
        bottom_button_layout.setSpacing(10)
        bottom_button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(250, 60)
        self.back_btn.setStyleSheet("""
            QPushButton {
                font-size: 28px;
                font-weight: bold;
                border-radius: 15px;
                padding: 20px 40px;
                background-color: #6c757d;
                color: white;
                border: 4px solid #5a6268;
                border-bottom: 8px solid #4e555b;
            }
            QPushButton:hover {
                background-color: #868e96;
                border-bottom: 8px solid #4e555b;
            }
            QPushButton:pressed {
                background-color: #5a6268;
                border-bottom: 4px solid #4e555b;
                padding-top: 24px;
            }
        """)
        self.back_btn.clicked.connect(self.goto_back)

        self.next_btn = QPushButton("Tiếp theo")
        self.next_btn.setFixedSize(250, 60)
        self.next_btn.setStyleSheet("""
            QPushButton {
                font-size: 28px;
                font-weight: bold;
                border-radius: 15px;
                padding: 20px 40px;
                background-color: #28a745;
                color: white;
                border: 4px solid #218838;
                border-bottom: 8px solid #1e7e34;
            }
            QPushButton:hover {
                background-color: #38c172;
                border-bottom: 8px solid #1e7e34;
            }
            QPushButton:pressed {
                background-color: #218838;
                border-bottom: 4px solid #1e7e34;
                padding-top: 24px;
            }
        """)
        self.next_btn.setEnabled(False)
        self.next_btn.clicked.connect(self.go_to_auth_selection)

        bottom_button_layout.addWidget(self.back_btn)
        bottom_button_layout.addWidget(self.next_btn)

        # Thêm vào inner layout
        inner_layout.addWidget(self.label)
        inner_layout.addWidget(self.mssv_input, alignment=Qt.AlignmentFlag.AlignCenter)
        inner_layout.addWidget(self.status_label)
        inner_layout.addWidget(self.verify_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        inner_layout.addSpacing(10)
        inner_layout.addLayout(bottom_button_layout)

        # Thêm khoảng cách cuối để tránh đụng bàn phím
        inner_layout.addSpacing(10)

        outer_layout.addLayout(inner_layout)
        inner_layout.addStretch(1)
        outer_layout.addStretch(1)
    def validate_mssv(self):
        mssv = self.mssv_input.text().strip()
        self.status_label.clear()
        self.mssv_valid = False
        self.next_btn.setEnabled(False)

        if not mssv:
            self.status_label.setText("❌ Vui lòng nhập đầy đủ MSSV.")
            self.status_label.setStyleSheet("color: red; font-size: 20px;")
            return

        email = get_email_by_mssv(mssv)
        if not email:
            self.status_label.setText("❌ MSSV chưa tồn tại trong hệ thống.")
            self.status_label.setStyleSheet("color: red; font-size: 20px;")
            return

        self.stacked_widget.current_mssv = mssv
        self.stacked_widget.current_email = email

        self.status_label.setText("✅ MSSV hợp lệ.")
        self.status_label.setStyleSheet("color: green; font-size: 20px;")
        self.mssv_valid = True
        self.next_btn.setEnabled(True)

    def go_to_auth_selection(self):
        if self.mssv_valid:
            self.stacked_widget.setCurrentIndex(14)
        else:
            QMessageBox.warning(self, "Chưa xác nhận", "Vui lòng xác nhận MSSV trước.")

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(0)

    def clear_all_fields(self):
        self.mssv_input.clear()
        self.status_label.clear()
        self.mssv_valid = False
        self.next_btn.setEnabled(False)