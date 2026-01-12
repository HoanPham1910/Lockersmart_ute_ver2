from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox, QHBoxLayout
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from fingerprint_manager import FingerprintManager
from user_manager import update_fingerprint_id, get_all_fingerprint_ids  # dùng hàm mới

class FingerprintRegisterThread(QThread):
    success = pyqtSignal(list)
    failed = pyqtSignal(str)

    def __init__(self, mssv, hoten, status_callback=None):
        super().__init__()
        self.mssv = mssv
        self.hoten = hoten
        self.status_callback = status_callback

    def run(self):
        try:
            used_ids = set(get_all_fingerprint_ids())
            fp = FingerprintManager()
            id_list = fp.enroll_fingerprint(used_ids, status_callback=self.status_callback)
            self.success.emit(id_list)
        except Exception as e:
            self.failed.emit(str(e))

class UserFingerprintRegister(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()
        self.showFullScreen()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(40)
        layout.setContentsMargins(0, 0, 0, 0)

        self.label_title = QLabel("Đăng ký vân tay")
        self.label_title.setStyleSheet("font-size: 60px; font-weight: bold; color: black;")
        self.label_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.label_status = QLabel("")
        self.label_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_status.setStyleSheet("font-size: 36px; color: #27ae60; font-weight: bold;")

        # Nút bắt đầu
        self.btn_register = QPushButton("Bắt đầu")
        self.btn_register.setFixedSize(450, 150)
        self.btn_register.setStyleSheet("""
            QPushButton {
                font-size: 44px;
                font-weight: bold;
                border-radius: 20px;
                padding: 30px 60px;
                background-color: #e91e63;
                color: white;
            }
            QPushButton:hover {
                background-color: #c2185b;
            }
            QPushButton:pressed {
                background-color: #ad1457;
            }
        """)
        self.btn_register.clicked.connect(self.handle_register)

        # Nút bỏ qua
        self.btn_skip = QPushButton("Bỏ qua")
        self.btn_skip.setFixedSize(450, 150)
        self.btn_skip.setStyleSheet("""
            QPushButton {
                font-size: 44px;
                font-weight: bold;
                border-radius: 20px;
                padding: 30px 60px;
                background-color: #9e9e9e;
                color: white;
            }
            QPushButton:hover {
                background-color: #757575;
            }
            QPushButton:pressed {
                background-color: #616161;
            }
        """)
        self.btn_skip.clicked.connect(self.skip_register)

        layout.addStretch()
        layout.addWidget(self.label_title)
        layout.addWidget(self.label_status)
        layout.addWidget(self.btn_register, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.btn_skip, alignment=Qt.AlignmentFlag.AlignCenter)  # Thêm nút skip
        layout.addStretch()

        self.setLayout(layout)

    def handle_register(self):
        mssv = getattr(self.stacked_widget, "current_mssv", None)
        hoten = getattr(self.stacked_widget, "current_hoten", None)

        if not mssv or not hoten:
            QMessageBox.warning(self, "Thiếu thông tin", "Không tìm thấy MSSV hoặc họ tên người dùng.")
            return

        self.label_status.setText("⏳ Đang tiến hành đăng ký vân tay...")
        self.btn_register.setEnabled(False)

        self.thread = FingerprintRegisterThread(mssv, hoten, status_callback=self.update_status)
        self.thread.success.connect(lambda ids: self.on_success(mssv, ids))
        self.thread.failed.connect(self.on_failure)
        self.thread.start()

    def update_status(self, msg):
        self.label_status.setText(msg)

    def on_success(self, mssv, id_list):
        id_str = "|".join(id_list)
        try:
            update_fingerprint_id(mssv, id_str)
            QMessageBox.information(self, "Thành công", f"Đăng ký vân tay thành công!\nID: {id_str}")
            self.clear_all_fields()
            self.stacked_widget.setCurrentIndex(10)
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể lưu fingerprint: {str(e)}")
            self.label_status.setText("")
            self.btn_register.setEnabled(True)

    def on_failure(self, msg):
        QMessageBox.critical(self, "Thất bại", f"❌ {msg}")
        self.label_status.setText("")
        self.btn_register.setEnabled(True)

    def clear_all_fields(self):
        self.label_status.setText("")
        self.btn_register.setEnabled(True)

    def skip_register(self):
        """Bỏ qua đăng ký và chuyển màn hình."""
        self.clear_all_fields()
        self.stacked_widget.setCurrentIndex(10)
