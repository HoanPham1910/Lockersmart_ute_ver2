from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import pyqtSignal, Qt, QThread
from return_1 import Ui_user_return
import requests
from PyQt6.QtWidgets import QMessageBox
from custom_line_edit import CustomLineEdit
from locker_opener import open_locker
API_BASE = "http://localhost:8080"    # Flask server address


class APIWorker(QThread):
    """Worker thread for API calls to avoid blocking UI"""
    finished = pyqtSignal()
    error = pyqtSignal(str)
    success = pyqtSignal(dict)
    
    def __init__(self, method, url, data=None, params=None):
        super().__init__()
        self.method = method
        self.url = url
        self.data = data
        self.params = params
    
    def run(self):
        try:
            if self.method == 'GET':
                response = requests.get(self.url, params=self.params, timeout=5)
            elif self.method == 'POST':
                response = requests.post(self.url, json=self.data, timeout=5)
            elif self.method == 'DELETE':
                response = requests.delete(self.url, timeout=5)
            else:
                raise ValueError(f"Unsupported method: {self.method}")
            
            response.raise_for_status()
            self.success.emit(response.json())
            
        except requests.exceptions.ConnectionError:
            self.error.emit("Không thể kết nối đến server. Kiểm tra kết nối mạng.")
        except requests.exceptions.Timeout:
            self.error.emit("Hết thời gian kết nối. Server không phản hồi.")
        except requests.exceptions.HTTPError as e:
            self.error.emit(f"Lỗi HTTP: {e.response.status_code}")
        except Exception as e:
            self.error.emit(f"Lỗi: {str(e)}")
        finally:
            self.finished.emit()


class UserReturnWindow(QtWidgets.QWidget):
    input_focused = pyqtSignal(object)

    def __init__(self, stacked_widget=None):
        super().__init__()
        self.stacked_widget = stacked_widget

        self.ui = Ui_user_return()
        self.ui.setupUi(self)

        # ===== State =====
        self.current_worker = None

        # ===== Replace password QLineEdit with CustomLineEdit =====
        old_widget = self.ui.line_pass_borrow
        
        # Remove old widget from parent layout if it exists
        if old_widget.parent():
            old_layout = old_widget.parent().layout()
            if old_layout:
                old_layout.removeWidget(old_widget)
        old_widget.deleteLater()
        
        # Create new CustomLineEdit
        self.ui.line_pass_borrow = CustomLineEdit()
        new = self.ui.line_pass_borrow
        new.setObjectName("line_pass_borrow")
        new.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        new.setPlaceholderText("Nhập Password")
        new.setMinimumHeight(45)
        new.setMinimumWidth(260)
        new.setStyleSheet("""
            QLineEdit {
                background: white;
                color: black;
                border: 2px solid black;
                border-radius: 10px;
                padding: 6px 10px;
                selection-background-color: #bcdcff;
                selection-color: black;
            }

            QLineEdit:focus {
                border: 2px solid #1e90ff;
            }

            QLineEdit::placeholder {
                color: #8a8a8a;
            }
        """)

        # ✅ Connect CustomLineEdit focused signal
        if hasattr(new, 'focused'):
            new.focused.connect(self._on_line_edit_focused)
        
        # Also connect directly to keyboard if stacked_widget exists
        if self.stacked_widget and hasattr(self.stacked_widget, 'keyboard'):
            if hasattr(new, 'focused'):
                new.focused.connect(
                    lambda widget: (
                        self.stacked_widget.keyboard.set_target_input(widget),
                        self.stacked_widget.keyboard.show()
                    )
                )

        # ===== Khai báo nút =====
        self.bt_return = self.ui.bt_return
        self.bt_back = self.ui.bt_back_1
        self.bt_reload = self.ui.bt_reload

        self.bt_return.setFixedWidth(180)
        self.bt_return.setFixedHeight(90)

        self.bt_reload.setFixedWidth(180)
        self.bt_reload.setFixedHeight(90)

        self.ui.combo_mssv.setFixedWidth(220)
        self.ui.combo_mssv.setFixedHeight(50)

        # ===== Layout =====
        mssv_h = QHBoxLayout()
        mssv_h.addStretch()
        mssv_h.addWidget(self.ui.mssv_label)
        mssv_h.addSpacing(30)
        mssv_h.addWidget(self.ui.combo_mssv)
        mssv_h.addStretch()

        pass_h = QHBoxLayout()
        pass_h.addStretch()
        pass_h.addWidget(self.ui.label)
        pass_h.addSpacing(30)
        pass_h.addWidget(self.ui.line_pass_borrow)
        pass_h.addStretch()

        # ===== Return and Reload buttons side by side =====
        button_h = QHBoxLayout()
        button_h.addStretch()
        button_h.addWidget(self.bt_return)
        button_h.addSpacing(20)
        button_h.addWidget(self.bt_reload)
        button_h.addStretch()

        back_h = QHBoxLayout()
        back_h.addStretch()
        back_h.addWidget(self.bt_back)

        layout = QVBoxLayout()
        layout.addWidget(self.ui.lb_title, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        layout.addLayout(mssv_h)
        layout.addStretch()
        layout.addLayout(pass_h)
        layout.addStretch()
        layout.addLayout(button_h)
        layout.addStretch()
        layout.addLayout(back_h)
        self.setLayout(layout)

        # ===== EVENT =====
        self.bt_return.clicked.connect(self.handle_return)
        self.bt_back.clicked.connect(self.handle_back)
        self.bt_reload.clicked.connect(self.handle_reload)

        # ===== Load students on startup =====
        self._load_students_list()

    # ✅ ADD THIS METHOD
    def _on_line_edit_focused(self, widget):
        """Emit input_focused signal when CustomLineEdit is focused"""
        self.input_focused.emit(widget)

    # ==========================
    # Load students from API
    # ==========================
    def _load_students_list(self):
        """Load students list from database via API"""
        self.bt_return.setEnabled(False)
        self.bt_return.setText("Đang tải danh sách...")

        self.current_worker = APIWorker("GET", f"{API_BASE}/api/students")
        self.current_worker.success.connect(self._on_students_loaded)
        self.current_worker.error.connect(self._on_load_error)
        self.current_worker.start()

    def _on_students_loaded(self, response):
        """Handle successful student list loading"""
        if response.get("success"):
            students = response.get("students", [])
            mssv_list = [s["mssv"] for s in students]

            self.ui.combo_mssv.clear()
            self.ui.combo_mssv.addItems(mssv_list)

            self.bt_return.setText("Trả đồ")
            self.bt_return.setEnabled(True)
        else:
            self._on_load_error("Không thể tải danh sách sinh viên")

    def _on_load_error(self, msg):
        """Handle loading error"""
        QMessageBox.critical(self, "Lỗi", msg)
        self.bt_return.setText("Trả đồ")
        self.bt_return.setEnabled(True)

    # ==========================
    # 1) Handle return request
    # ==========================
    def handle_return(self):
        """Verify OTP, delete student data, and open locker"""
        mssv = self.ui.combo_mssv.currentText().strip()
        otp = self.ui.line_pass_borrow.text().strip()

        if not mssv or not otp:
            QMessageBox.warning(self, "Thiếu dữ liệu", "Vui lòng nhập MSSV và Password.")
            return

        self.bt_return.setEnabled(False)
        self.bt_return.setText("Đang xử lý...")

        # --- 1) Verify OTP ---
        self.current_worker = APIWorker("POST", f"{API_BASE}/api/check_otp", 
                                       data={"mssv": mssv, "otp": otp})
        self.current_worker.success.connect(lambda resp: self._on_otp_verified(resp, mssv))
        self.current_worker.error.connect(self._on_return_error)
        self.current_worker.start()

    def _on_otp_verified(self, response, mssv):
        """After OTP verification, delete student record from database"""
        if not response.get("ok"):
            msg = response.get("msg", "Password không đúng")
            QMessageBox.critical(self, "Sai mật khẩu", msg)
            self.bt_return.setEnabled(True)
            self.bt_return.setText("Trả đồ")
            return

        # --- 2) Delete student data from database (using public endpoint) ---
        self.current_worker = APIWorker("DELETE", f"{API_BASE}/api/return/student/{mssv}")
        self.current_worker.success.connect(lambda resp: self._on_student_deleted(resp, mssv))
        self.current_worker.error.connect(self._on_return_error)
        self.current_worker.start()

    def _on_student_deleted(self, response, mssv):
        """After deletion, show success and open locker"""
        if response.get("success"):
            QMessageBox.information(self, "Thành công", 
                                   f"MSSV {mssv} đã trả đồ")
            
            # --- 3) Open locker for return ---
            print(f">> Tủ đang mở để nhận đồ trả về từ {mssv}...")
            # Uncomment this if you have locker control:
            open_locker(2)
        else:
            msg = response.get("message", "Không thể xóa dữ liệu")
            QMessageBox.warning(self, "Cảnh báo", f"Trả đồ thành công nhưng: {msg}")

        # --- 4) Reset UI ---
        self.ui.line_pass_borrow.clear()
        self._reload_students_list()

    def _on_return_error(self, msg):
        """Handle API errors during return process"""
        QMessageBox.critical(self, "Lỗi API", msg)
        self.bt_return.setEnabled(True)
        self.bt_return.setText("Trả đồ")

    def _reload_students_list(self):
        """Reload students list after successful return"""
        self.current_worker = APIWorker("GET", f"{API_BASE}/api/students")
        self.current_worker.success.connect(self._on_students_loaded)
        self.current_worker.error.connect(self._on_load_error)
        self.current_worker.start()

    # ==========================
    # 2) Reload button
    # ==========================
    def handle_reload(self):
        """Reload students list from database"""
        self.bt_reload.setEnabled(False)
        self.bt_reload.setText("Đang tải...")
        self._reload_students_list()
        self.bt_reload.setText("Làm mới")
        self.bt_reload.setEnabled(True)

    # ==========================
    # 3) Back button
    # ==========================
    def handle_back(self):
        """Return to main page"""
        self.ui.line_pass_borrow.clear()
        if self.stacked_widget:
            self.stacked_widget.setCurrentIndex(0)

    def clear_all_fields(self):
        """Clear all fields when page changes"""
        self.ui.combo_mssv.setCurrentIndex(0)
        self.ui.line_pass_borrow.clear()

# ---- Test run ----
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)

    window = UserReturnWindow()
    window.show()

    sys.exit(app.exec())