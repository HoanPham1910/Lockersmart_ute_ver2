from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox, QHBoxLayout
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from fingerprint_manager import FingerprintManager
from user_manager import get_fingerprint_ids_by_mssv, get_locker_by_mssv, log_access
from locker_opener import open_locker
import time

class FingerprintVerifyThread(QThread):
    success = pyqtSignal()
    failed = pyqtSignal(str)

    def __init__(self, expected_ids):
        super().__init__()
        self.expected_ids = expected_ids

    def run(self):
        try:
            fp = FingerprintManager()
            fp.ser.reset_input_buffer()
            result = fp.verify_fingerprint(self.expected_ids)
            if result:
                self.success.emit()
            else:
                fp.ser.reset_input_buffer()
                fp.ser.write(b"RESET\n")
                time.sleep(2)
                self.failed.emit("Vân tay không khớp!")
        except Exception as e:
            self.failed.emit(str(e))

class UserFingerprintLogin(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(100, 100, 100, 100)
        outer_layout.setSpacing(60)
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.label_title = QLabel("Đăng nhập bằng Vân tay")
        self.label_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_title.setStyleSheet("font-size: 48px; font-weight: bold; color: #001F8B;")
        outer_layout.addWidget(self.label_title)

        self.label_status = QLabel("Vui lòng đặt ngón tay trước khi xác thực")
        self.label_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_status.setStyleSheet("font-size: 24px; color: #27ae60;")
        outer_layout.addWidget(self.label_status)

        # Nút chính
        button_style = """
            QPushButton {
                font-size: 24px;
                font-weight: bold;
                border-radius: 10px;
                padding: 15px 30px;
                background-color: #6c757d; /* xám */
                color: white;
                border: 4px solid #495057; /* xám đậm hơn */
                border-bottom: 10px solid #495057;;
            }
            QPushButton:hover {
                background-color: #5a6268; /* xám hover */

                border-bottom: 10px solid #5a6268;
            }
            QPushButton:pressed {
                background-color: #5a6268; /* xám hover */
                border-bottom: 10px solid #5a6268;
                padding-top: 17px;
            }
        """

        # Nút phụ
        back_button_style = """
            QPushButton {
                font-size: 28px;
                font-weight: bold;
                border-radius: 20px;
                padding: 30px 60px;
                background-color: #6c757d;
                color: white;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """

        button_row = QHBoxLayout()
        button_row.setSpacing(80)
        button_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(400, 150)
        self.back_btn.setStyleSheet(back_button_style)
        self.back_btn.clicked.connect(self.go_back)
        button_row.addWidget(self.back_btn)

        self.btn_verify = QPushButton("Quét vân tay")
        self.btn_verify.setFixedSize(400, 150)
        self.btn_verify.setStyleSheet(button_style)
        self.btn_verify.clicked.connect(self.handle_verify)
        button_row.addWidget(self.btn_verify)

        outer_layout.addLayout(button_row)
        self.setLayout(outer_layout)

    def handle_verify(self):
        mssv = getattr(self.stacked_widget, "current_mssv", None)
        if not mssv:
            QMessageBox.warning(self, "Thiếu thông tin", "Không tìm thấy MSSV từ bước trước.")
            return

        ids = get_fingerprint_ids_by_mssv(mssv)
        if not ids:
            QMessageBox.critical(self, "Lỗi", "Không tìm thấy MSSV hoặc chưa đăng ký vân tay")
            return

        self.label_status.setText("Đang xác thực vân tay.....")
        self.btn_verify.setEnabled(False)

        self.thread = FingerprintVerifyThread(ids)
        self.thread.success.connect(self.on_success)
        self.thread.failed.connect(self.on_failure)
        self.thread.start()

    def on_success(self):
        mssv = getattr(self.stacked_widget, "current_mssv", None)
        so_tu = get_locker_by_mssv(mssv)

        if so_tu:
            try:
                open_locker(so_tu)
                log_access(so_tu, mssv)
                self.clear_all_fields()
                self.stacked_widget.setCurrentIndex(0)
            except Exception as e:
                QMessageBox.critical(self, "Lỗi mở tủ", f"Vân tay đúng nhưng mở tủ lỗi:\n{e}")
        else:
            QMessageBox.warning(self, "Thiếu dữ liệu", "Không tìm thấy số tủ tương ứng trong cơ sở dữ liệu.")
            self.clear_all_fields()

    def on_failure(self, msg):
        QMessageBox.critical(self, "Thất bại", f"❌ {msg}")
        self.label_status.setText("Vui lòng đặt ngón tay trước khi xác thực")
        self.btn_verify.setEnabled(True)

    def go_back(self):
        self.stacked_widget.setCurrentIndex(1)

    def clear_all_fields(self):
        self.label_status.setText("Vui lòng đặt ngón tay trước khi xác thực")
        self.btn_verify.setEnabled(True)