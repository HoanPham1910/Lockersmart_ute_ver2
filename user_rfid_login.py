from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox, QHBoxLayout, QApplication
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from rfid_reader import RFIDReader
from locker_opener import open_locker
from user_manager import log_access
import sqlite3
import sys
DB_PATH = "locker_system.db"

class RFIDLoginWorker(QThread):
    success = pyqtSignal(str, int)
    fail = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.reader = RFIDReader()

    def run(self):
        uid = self.reader.register_rfid()
        self.reader.close()
        if uid:
            result = self.check_in_database(uid)
            if result:
                email, locker_id = result
                self.success.emit(email, locker_id)
            else:
                self.fail.emit()
        else:
            self.fail.emit()

    def check_in_database(self, uid):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT email, locker_id FROM users WHERE rfid_uid = ?", (uid,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return row[0], row[1]
        return None

class UserRFIDLogin(QWidget):
    def __init__(self, stacked_widget, previous_index=0):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.previous_index = previous_index
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(100, 100, 100, 100)
        outer_layout.setSpacing(60)
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Tiêu đề
        self.title_label = QLabel("Đăng nhập bằng Thẻ RFID")
        self.title_label.setStyleSheet("font-size: 48px; font-weight: bold; color: #001F8B;")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout.addWidget(self.title_label)

        # Trạng thái
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-size: 28px; color: #2ecc71;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setVisible(False)
        outer_layout.addWidget(self.status_label)

        # Style nút
        # Style nút chính
        main_button_style = """
            QPushButton {
                font-size: 24px;
                font-weight: bold;
                border-radius: 10px;
                padding: 15px 30px;
                background-color: #28a745; /* xanh lá */
                color: white;
                border: 4px solid #1e7e34; /* xanh lá đậm hơn */
                border-bottom: 10px solid #1e7e34;
            }
            QPushButton:hover {
                background-color: #218838; /* xanh lá hover */
                border-bottom: 10px solid #218838;
            }
            QPushButton:pressed {
                background-color: #218838; /* xanh lá hover */
                border-bottom: 10px solid #218838;
                padding-top: 17px;
            }
        """

        # Style nút quay lại
        back_button_style = """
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


        # Hai nút Quay lại / Quét thẻ
        button_row = QHBoxLayout()
        button_row.setSpacing(80)
        button_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(400, 150)
        self.back_btn.setStyleSheet(back_button_style)
        self.back_btn.clicked.connect(self.go_back)
        button_row.addWidget(self.back_btn)

        self.start_btn = QPushButton("Quét thẻ")
        self.start_btn.setFixedSize(400, 150)
        self.start_btn.setStyleSheet(main_button_style)
        self.start_btn.clicked.connect(self.start_reading)
        button_row.addWidget(self.start_btn)

        outer_layout.addLayout(button_row)

    def start_reading(self):
        self.start_btn.setEnabled(False)
        self.back_btn.setEnabled(False)
        self.status_label.setText("⏳ Đang quét thẻ, vui lòng chờ...")
        self.status_label.setVisible(True)
        self.worker = RFIDLoginWorker()
        self.worker.success.connect(self.on_success)
        self.worker.fail.connect(self.on_fail)
        self.worker.start()

    def on_success(self, email, locker_id):
        self.status_label.setText("✅ Đăng nhập thành công!")
        try:
            open_locker(locker_id)
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT mssv FROM users WHERE email = ?", (email,))
            row = cursor.fetchone()
            conn.close()

            if row:
                mssv = row[0]
                log_access(locker_id, mssv)

            QMessageBox.information(self, "Mở tủ", f"✅ Đã mở tủ số {locker_id} cho bạn.")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi mở tủ", f"Đăng nhập thành công nhưng không mở được tủ:\n{e}")
        self.clear_all_fields()
        self.stacked_widget.setCurrentIndex(0)

    def on_fail(self):
        self.status_label.setText("❌ UID không tồn tại trong hệ thống.")
        self.status_label.setVisible(True)
        try:
            reader = RFIDReader()
            reader.reset()
            reader.close()
        except Exception as e:
            print(f"[⚠] Gửi RESET thất bại: {e}")
        QMessageBox.warning(self, "Lỗi", "Không tìm thấy UID RFID hợp lệ.")
        self.start_btn.setEnabled(True)
        self.back_btn.setEnabled(True)

    def go_back(self):
        self.stacked_widget.setCurrentIndex(1)

    def clear_all_fields(self):
        self.status_label.setText("")
        self.status_label.setVisible(False)
        self.start_btn.setEnabled(True)
        self.back_btn.setEnabled(True)
