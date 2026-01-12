from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QMessageBox, QSizePolicy
from PyQt6.QtCore import Qt
from user_manager import delete_selected_user

class UserFunctionWindow(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.setSpacing(60)
        main_layout.setContentsMargins(100, 100, 100, 100)
        main_layout.addStretch(1)
        # ✅ Tiêu đề (giảm font-size để không bị tràn)
        title = QLabel("CHỨC NĂNG NGƯỜI DÙNG")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 48px; font-weight: bold; color: #001F8B;")
        main_layout.addWidget(title)

        # Style dùng chung cho 2 nút đầu
        button_style = """
            QPushButton {
                font-size: 44px;
                font-weight: bold;
                border-radius: 20px;
                padding: 30px 60px;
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
                padding-top: 34px; /* tạo hiệu ứng tụt xuống */
            }
        """

        # Style riêng cho nút Quay lại
        back_button_style = """
                QPushButton {
                font-size: 44px;
                font-weight: bold;
                border-radius: 20px;
                padding: 30px 60px;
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
                padding-top: 34px;
            }

        """

        # HBox chứa 2 nút ngang hàng: Đăng nhập và Trả tủ
        button_row = QHBoxLayout()
        button_row.setSpacing(100)
        button_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.login_btn = QPushButton("Đăng nhập")
        self.login_btn.setFixedSize(400, 150)
        self.login_btn.setStyleSheet(button_style)
        self.login_btn.clicked.connect(self.goto_login)
        button_row.addWidget(self.login_btn)

        self.return_btn = QPushButton("Trả tủ")
        self.return_btn.setFixedSize(400, 150)
        self.return_btn.setStyleSheet(button_style)
        self.return_btn.clicked.connect(self.return_locker)
        button_row.addWidget(self.return_btn)

        main_layout.addLayout(button_row)

        # Nút Quay lại
        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(400, 150)
        self.back_btn.setStyleSheet(back_button_style)
        self.back_btn.clicked.connect(self.go_back)
        main_layout.addWidget(self.back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(main_layout)
        main_layout.addStretch(1)
    def goto_login(self):
        self.stacked_widget.setCurrentIndex(1)

    def return_locker(self):
        mssv = getattr(self.stacked_widget, "current_mssv", None)
        if not mssv:
            QMessageBox.warning(self, "Thiếu MSSV", "⚠️ Không xác định được người dùng.")
            return

        confirm = QMessageBox.question(
            self,
            "Xác nhận",
            "Bạn có chắc chắn muốn trả tủ và xoá toàn bộ thông tin?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            success, message = delete_selected_user(mssv, reason="Người dùng trả tủ")
            if success:
                QMessageBox.information(self, "Thành công", message)
                self.stacked_widget.setCurrentIndex(0)
            else:
                QMessageBox.critical(self, "Lỗi", message)

    def go_back(self):
        self.stacked_widget.setCurrentIndex(2)
