from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from rfid_reader import RFIDReader
from user_manager import save_rfid_uid, rfid_exists  # THÊM import hàm kiểm tra

class RFIDWorker(QThread):
    finished = pyqtSignal(str)
    failed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.reader = RFIDReader()

    def run(self):
        uid = self.reader.register_rfid()
        self.reader.close()
        if uid:
            self.finished.emit(uid)
        else:
            self.failed.emit()

class RFIDRegister(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()
        self.showFullScreen()  # Kích hoạt chế độ fullscreen

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(40)
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        outer_layout.addStretch()

        # Tiêu đề
        self.title_label = QLabel("Đăng ký thẻ RFID")
        self.title_label.setStyleSheet("font-size: 60px; font-weight: bold; color: black;")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout.addWidget(self.title_label)

        # Label trạng thái
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-size: 36px; font-weight: bold; color: #2ecc71;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout.addWidget(self.status_label)

        # Nút bắt đầu
        self.start_btn = QPushButton("Bắt đầu")
        self.start_btn.setFixedSize(450, 150)
        self.start_btn.setStyleSheet("""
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
        self.start_btn.clicked.connect(self.start_reading)
        outer_layout.addWidget(self.start_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # Nút bỏ qua
        self.skip_btn = QPushButton("Bỏ qua")
        self.skip_btn.setFixedSize(450, 150)
        self.skip_btn.setStyleSheet("""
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
        self.skip_btn.clicked.connect(self.skip_register)
        outer_layout.addWidget(self.skip_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        outer_layout.addStretch()

        self.setLayout(outer_layout)

    def start_reading(self):
        self.start_btn.setEnabled(False)
        self.status_label.setText("⏳ Đang quét thẻ, vui lòng chờ...")

        self.worker = RFIDWorker()
        self.worker.finished.connect(self.on_success)
        self.worker.failed.connect(self.on_fail)
        self.worker.start()

    def on_success(self, uid):
        self.status_label.setText(f"Đã quét được UID: {uid}")

        if rfid_exists(uid):
            QMessageBox.critical(self, "Lỗi", f"Thẻ RFID {uid} đã được đăng ký trước đó!\nVui lòng dùng thẻ khác.")
            self.start_btn.setEnabled(True)
            return

        info = getattr(self.stacked_widget, "new_user_info", None)
        if not info:
            QMessageBox.critical(self, "Lỗi", "Không tìm thấy thông tin người dùng.")
            return

        email = info["email"]
        save_rfid_uid(email, uid)

        QMessageBox.information(self, "Thành công", "Đăng ký RFID thành công!")
        self.stacked_widget.setCurrentIndex(12)

    def on_fail(self):
        self.status_label.setText("❌ Không quét được thẻ. Vui lòng thử lại.")

        try:
            reader = RFIDReader()
            reader.reset()
            reader.close()
        except Exception as e:
            print(f"[⚠] Gửi RESET thất bại: {e}")

        QMessageBox.warning(self, "Lỗi", "Không thể đọc thẻ RFID.")
        self.start_btn.setEnabled(True)

    def clear_all_fields(self):
        self.status_label.setText("")
        self.start_btn.setEnabled(True)

    def skip_register(self):
        """Bỏ qua đăng ký RFID và chuyển sang màn hình tiếp theo"""
        self.clear_all_fields()
        self.stacked_widget.setCurrentIndex(9)
