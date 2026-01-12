from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox,
    QHBoxLayout, QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from otp_manager import verify_otp, generate_otp
from otp_sender import send_otp_email
from user_manager import register_user
from custom_line_edit import CustomLineEdit

class OTPSenderThread(QThread):
    success = pyqtSignal()
    failed = pyqtSignal(str)

    def __init__(self, email, otp):
        super().__init__()
        self.email = email
        self.otp = otp

    def run(self):
        try:
            send_otp_email(self.email, self.otp)
            self.success.emit()
        except Exception as e:
            self.failed.emit(str(e))

class AdminRegisterOTP(QWidget):
    input_focused = pyqtSignal(object)

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.otp_verified = False
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 10, 0, 0)
        outer_layout.setSpacing(10)

        inner_layout = QVBoxLayout()
        inner_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        inner_layout.setSpacing(20)

        self.label = QLabel("🔐 Nhập mã OTP")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("font-size: 36px; font-weight: bold; color: black;")

        self.otp_input = CustomLineEdit()
        self.otp_input.setPlaceholderText("Mã OTP gồm 6 chữ số")
        self.otp_input.setFixedHeight(50)
        self.otp_input.setFixedWidth(500)
        self.otp_input.setStyleSheet("font-size: 24px;")
        self.otp_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.otp_input.focused.connect(self.stacked_widget.keyboard.set_target_input)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        otp_button_layout = QHBoxLayout()
        otp_button_layout.setSpacing(30)
        otp_button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verify_btn = QPushButton("Xác nhận")
        self.verify_btn.setFixedSize(180, 60)
        self.verify_btn.setObjectName("adminButton")
        self.verify_btn.setStyleSheet("""
            QPushButton#adminButton {
                background-color: #E91E63;
                color: white;
                font-size: 22px;
                border-radius: 8px;
            }
            QPushButton#adminButton:hover {
                background-color: #c2185b;
            }
            QPushButton#adminButton:pressed {
                background-color: #880e4f;
            }
        """)

        self.resend_btn = QPushButton("Gửi lại OTP")
        self.resend_btn.setFixedSize(180, 60)
        self.resend_btn.setObjectName("adminButton")
        self.resend_btn.setStyleSheet("""
QPushButton#adminButton {
                background-color: #E91E63;
                color: white;
                font-size: 22px;
                border-radius: 8px;
            }
            QPushButton#adminButton:hover {
                background-color: #c2185b;
            }
            QPushButton#adminButton:pressed {
                background-color: #880e4f;
            }
        """)

        otp_button_layout.addWidget(self.verify_btn)
        otp_button_layout.addWidget(self.resend_btn)

        bottom_button_layout = QHBoxLayout()
        bottom_button_layout.setSpacing(30)
        bottom_button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(180, 60)
        self.back_btn.setStyleSheet("font-size: 22px;")
        self.back_btn.setObjectName("secondaryButton")

        self.next_btn = QPushButton("Tiếp theo")
        self.next_btn.setFixedSize(180, 60)
        self.next_btn.setStyleSheet("font-size: 22px;")
        self.next_btn.setObjectName("secondaryButton")
        self.next_btn.setEnabled(False)

        bottom_button_layout.addWidget(self.back_btn)
        bottom_button_layout.addWidget(self.next_btn)

        inner_layout.addWidget(self.label)
        inner_layout.addWidget(self.otp_input, alignment=Qt.AlignmentFlag.AlignCenter)
        inner_layout.addWidget(self.status_label)
        inner_layout.addLayout(otp_button_layout)
        inner_layout.addSpacing(30)
        inner_layout.addLayout(bottom_button_layout)
        inner_layout.addSpacing(60)

        outer_layout.addLayout(inner_layout)

        self.verify_btn.clicked.connect(self.verify_otp_and_register)
        self.resend_btn.clicked.connect(self.resend_otp)
        self.back_btn.clicked.connect(self.goto_back)
        self.next_btn.clicked.connect(self.goto_next)

    def verify_otp_and_register(self):
        otp_code = self.otp_input.text().strip()
        info = getattr(self.stacked_widget, "new_user_info", None)

        if not otp_code or not info:
            QMessageBox.warning(self, "Thiếu dữ liệu", "Vui lòng nhập OTP và kiểm tra thông tin.")
            return

        email = info["email"]
        valid, msg = verify_otp(email, otp_code)

        if not valid:
            QMessageBox.critical(self, "Sai OTP", msg)
            return

        success, _ = register_user(info["mssv"], info["name"], email)
        if success:
            self.status_label.setText("Đăng ký OTP thành công.")
            self.status_label.setStyleSheet("color: green")
            self.otp_verified = True
            self.next_btn.setEnabled(True)
        else:
            QMessageBox.critical(self, "Lỗi", "Không thể đăng ký người dùng.")

    def resend_otp(self):
        info = getattr(self.stacked_widget, "new_user_info", None)
        if not info:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy thông tin người dùng.")
            return

        email = info["email"]
        try:
            otp = generate_otp(email)
            self.status_label.setText("🔄 Đang gửi lại OTP...")
            self.status_label.setStyleSheet("color: orange")

            self.thread = OTPSenderThread(email, otp)
            self.thread.success.connect(self.otp_sent_success)
            self.thread.failed.connect(self.otp_sent_failed)
            self.thread.start()

        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Gửi lại OTP thất bại: {str(e)}")

    def otp_sent_success(self):
        info = getattr(self.stacked_widget, "new_user_info", None)
        email = info["email"] if info else ""
        self.status_label.setText(f"Đã gửi lại mã OTP đến {email}")
        self.status_label.setStyleSheet("color: green")

    def otp_sent_failed(self, error_message):
        QMessageBox.critical(self, "Lỗi", f"Gửi lại OTP thất bại: {error_message}")

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(7)

    def goto_next(self):
        if not self.otp_verified:
            QMessageBox.warning(self, "Chưa xác nhận OTP", "Vui lòng xác nhận OTP trước khi tiếp tục.")
            return
        self.stacked_widget.setCurrentIndex(12)

    def clear_all_fields(self):
        self.otp_input.clear()
        self.status_label.clear()
        self.otp_verified = False
        self.next_btn.setEnabled(False)
