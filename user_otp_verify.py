from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox, QHBoxLayout
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from user_manager import get_user_by_email, log_access
from otp_manager import verify_otp, generate_otp
from otp_sender import send_otp_email
from locker_opener import open_locker
from custom_line_edit import CustomLineEdit  # ✅ dùng để bắt focus

# ✅ Thread gửi lại OTP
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

class UserOTPVerify(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(100, 40, 100, 20)
        layout.setSpacing(20)
        layout.addStretch(1)
        # Tiêu đề
        self.label = QLabel("Nhập mã OTP:")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("font-size: 36px; font-weight: bold; color: black;")
        layout.addWidget(self.label)

        # Ô nhập OTP
        self.otp_input = CustomLineEdit()
        self.otp_input.setPlaceholderText("Mã OTP gồm 6 chữ số")
        self.otp_input.setFixedHeight(60)
        self.otp_input.setFixedWidth(500)
        self.otp_input.setStyleSheet("font-size: 24px;")
        self.otp_input.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.otp_input.focused.connect(self.stacked_widget.keyboard.set_target_input)  # ✅ liên kết bàn phím

        layout.addWidget(self.otp_input, alignment=Qt.AlignmentFlag.AlignCenter)

        # Nhãn trạng thái
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 20px;")
        layout.addWidget(self.status_label)

        # Hàng nút xác nhận và gửi lại
        button_row_layout = QHBoxLayout()
        button_row_layout.setSpacing(40)
        button_row_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verify_btn = QPushButton("Xác nhận")
        self.verify_btn.setFixedSize(200, 60)
        self.verify_btn.setStyleSheet("""
            font-size: 22px;
            background-color: #007bff;
            color: white;
            border-radius: 10px;
        """)
        self.verify_btn.clicked.connect(self.check_otp)

        self.resend_btn = QPushButton("Gửi lại OTP")
        self.resend_btn.setFixedSize(200, 60)
        self.resend_btn.setStyleSheet("""
            font-size: 22px;
            background-color: #007bff;
            color: white;
            border-radius: 10px;
        """)
        self.resend_btn.clicked.connect(self.resend_otp)

        button_row_layout.addWidget(self.verify_btn)
        button_row_layout.addWidget(self.resend_btn)
        layout.addLayout(button_row_layout)

        # Nút quay lại
        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(200, 60)
        self.back_btn.setStyleSheet("""
            font-size: 22px;
            background-color: #6c757d;
            color: white;
            border-radius: 10px;
        """)
        self.back_btn.clicked.connect(self.goto_back)
        layout.addWidget(self.back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()
        self.setLayout(layout)
        layout.addStretch(1)
    def check_otp(self):
        otp_code = self.otp_input.text().strip()
        email = getattr(self.stacked_widget, "user_email", None)

        if not otp_code:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập mã OTP.")
            return

        if not email:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy email người dùng.")
            return

        valid, msg = verify_otp(email, otp_code)
        if not valid:
            QMessageBox.critical(self, "OTP sai", msg)
            return

        user_info = get_user_by_email(email)
        mssv = user_info[0] if user_info else None
        locker_id = user_info[2] if user_info else None

        if locker_id:
            try:
                open_locker(locker_id)
                QMessageBox.information(self, "Mở tủ", f"✅ Đã mở tủ số {locker_id} cho bạn.")
            except Exception as e:
                QMessageBox.critical(self, "Lỗi mở tủ", f"OTP đúng nhưng mở tủ lỗi:\n{e}")
            if mssv and locker_id:
                log_access(locker_id, mssv)
        else:
            QMessageBox.warning(self, "Chưa có tủ", "Tài khoản này chưa được gán tủ.")

        self.goto_home()

    def resend_otp(self):
        email = getattr(self.stacked_widget, "user_email", None)
        if not email:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy email người dùng.")
            return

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
        email = getattr(self.stacked_widget, "user_email", None)
        self.status_label.setText(f"✅ Đã gửi lại mã OTP đến {email}")
        self.status_label.setStyleSheet("color: green")

    def otp_sent_failed(self, error_message):
        QMessageBox.critical(self, "Lỗi", f"Gửi lại OTP thất bại: {error_message}")

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(1)

    def goto_home(self):
        self.stacked_widget.setCurrentIndex(0)

    def clear_all_fields(self):
        self.otp_input.clear()
        self.status_label.clear()