from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox,
    QHBoxLayout
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
import re
from user_manager import user_exists, mssv_exists
from otp_manager import generate_otp
from otp_sender import send_otp_email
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

class AdminRegisterInfo(QWidget):
    input_focused = pyqtSignal(object)

    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.otp_sent_successfully = False
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(40, 10, 40, 10)
        outer_layout.setSpacing(8)
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        outer_layout.addStretch(1)
        title = QLabel("🧑‍💼 Thông tin người dùng")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: black;")
        outer_layout.addWidget(title)

        # Các ô nhập
        self.mssv_input = CustomLineEdit()
        self.name_input = CustomLineEdit()
        self.email_input = CustomLineEdit()

        for field, placeholder in zip(
            [self.mssv_input, self.name_input, self.email_input],
            ["Nhập MSSV", "Nhập Họ tên", "Nhập Email"]
        ):
            field.setPlaceholderText(placeholder)
            field.setFixedSize(400, 45)
            field.setStyleSheet("font-size: 18px; border-radius: 8px; padding-left: 10px;")
            field.focused.connect(self.input_focused.emit)
            outer_layout.addWidget(field, alignment=Qt.AlignmentFlag.AlignCenter)
        outer_layout.addSpacing(10)  # 📏 tăng khoảng cách sau các ô nhập

        # Thông báo
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 16px;")
        outer_layout.addWidget(self.status_label)

        # Nút gửi OTP
        self.send_otp_btn = QPushButton("Gửi mã OTP")
        self.send_otp_btn.setFixedSize(220, 55)
        self.send_otp_btn.setEnabled(False)
        self.send_otp_btn.setStyleSheet("""
            QPushButton {
        background-color: #e91e63;
        color: white;
        font-size: 20px;
        font-weight: bold;
        border-radius: 14px;
        border: 5px solid #c2185b;
        padding: 10px;
        }
        QPushButton:hover {
            background-color: #f06292;
            border: 5px solid #ad1457;
        }
        QPushButton:pressed {
            background-color: #ad1457;
            padding-top: 12px; /* Hiệu ứng nhấn xuống */
        }
    }
        """)
        self.send_otp_btn.clicked.connect(self.send_otp)
        outer_layout.addWidget(self.send_otp_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # Hai nút Quay lại / Tiếp theo
        button_layout = QHBoxLayout()
        button_layout.setSpacing(25)
        button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(220, 55)
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: #607D8B;
                color: white;
                font-size: 20px;
                font-weight: bold;
                border-radius: 14px;
                border: 3px solid #546E7A;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #78909C;
                border: 3px solid #455A64;
            }
            QPushButton:pressed {
                background-color: #455A64;
                padding-top: 12px;
            }
        """)
        self.back_btn.clicked.connect(self.goto_back)
        button_layout.addWidget(self.back_btn)

        self.next_btn = QPushButton("Tiếp theo")
        self.next_btn.setFixedSize(220, 55)
        self.next_btn.setEnabled(False)
        self.next_btn.setStyleSheet("""
            QPushButton {
        background-color: #607D8B;
        color: white;
        font-size: 20px;
        font-weight: bold;
        border-radius: 14px;
        border: 3px solid #546E7A;
        padding: 10px;
        }
        QPushButton:hover {
            background-color: #78909C;
            border: 3px solid #455A64;
        }
        QPushButton:pressed {
            background-color: #455A64;
            padding-top: 12px;
        }
        """)
        self.next_btn.clicked.connect(self.go_to_otp_window)
        button_layout.addWidget(self.next_btn)

        outer_layout.addSpacing(10)  # 👉 tạo khoảng cách giữa nút Gửi OTP và 2 nút bên dưới
        outer_layout.addLayout(button_layout)
        outer_layout.addSpacing(5)  # 👉 thêm khoảng cách với bàn phím



        self.setLayout(outer_layout)

        # Sự kiện thay đổi nội dung
        self.email_input.textChanged.connect(self.check_all_fields)
        self.name_input.textChanged.connect(self.check_all_fields)
        self.mssv_input.textChanged.connect(self.check_all_fields)
        outer_layout.addStretch(1)
    def is_valid_email(self, email):
        return re.match(r"^[^@]+@[^@]+\.[a-z]{2,4}$", email) is not None

    def check_all_fields(self):
        mssv = self.mssv_input.text().strip()
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()

        self.status_label.setText("")
        self.otp_sent_successfully = False
        self.next_btn.setEnabled(False)

        if not mssv or not name or not email:
            self.send_otp_btn.setEnabled(False)
            return

        if not self.is_valid_email(email):
            self.send_otp_btn.setEnabled(False)
            return

        if email.split(".")[-1] not in ["com", "vn", "edu"]:
            self.send_otp_btn.setEnabled(False)
            return

        if user_exists(email):
            self.status_label.setText("❌ Email đã tồn tại")
            self.status_label.setStyleSheet("color: red")
            self.send_otp_btn.setEnabled(False)
            return

        if mssv_exists(mssv):
            self.status_label.setText("❌ MSSV đã tồn tại")
            self.status_label.setStyleSheet("color: red")
            self.send_otp_btn.setEnabled(False)
            return
        self.send_otp_btn.setEnabled(True)
        self.status_label.setText("")

    def send_otp(self):
        mssv = self.mssv_input.text().strip()
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()

        try:
            otp = generate_otp(email)
            self.status_label.setText("🔄 Đang gửi OTP...")
            self.status_label.setStyleSheet("color: orange")

            self.stacked_widget.new_user_info = {
                "mssv": mssv,
                "name": name,
                "email": email
            }

            self.stacked_widget.current_mssv = mssv
            self.stacked_widget.current_hoten = name

            self.thread = OTPSenderThread(email, otp)
            self.thread.success.connect(self.otp_sent_success)
            self.thread.failed.connect(self.otp_sent_failed)
            self.thread.start()

        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Gửi OTP thất bại: {str(e)}")

    def otp_sent_success(self):
        self.status_label.setText("✅ Đã gửi OTP thành công.")
        self.status_label.setStyleSheet("color: green")
        self.otp_sent_successfully = True
        self.next_btn.setEnabled(True)

    def otp_sent_failed(self, error_message):
        QMessageBox.warning(self, "Lỗi", f"Gửi OTP thất bại: {error_message}")
        self.otp_sent_successfully = False
        self.next_btn.setEnabled(False)

    def go_to_otp_window(self):
        if self.otp_sent_successfully:
            self.stacked_widget.setCurrentIndex(8)
        else:
            QMessageBox.warning(self, "Chưa gửi OTP", "Vui lòng gửi OTP trước khi tiếp tục.")

    def clear_all_fields(self):
        self.mssv_input.clear()
        self.name_input.clear()
        self.email_input.clear()
        self.status_label.clear()
        self.send_otp_btn.setEnabled(False)
        self.next_btn.setEnabled(False)
        self.otp_sent_successfully = False

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(6)