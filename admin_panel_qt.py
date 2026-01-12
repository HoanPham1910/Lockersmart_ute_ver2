import sys
import csv
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QTableWidget, QTableWidgetItem, QLineEdit, QFileDialog,
    QMessageBox, QGridLayout, QHeaderView, QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import Qt
from user_manager import get_all_users, get_all_lockers, delete_selected_user
from admin_change_password import AdminChangePassword

DB_PATH = "locker_system.db"

class AdminPanelWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Bảng Quản Lý Tủ Đồ - Admin")
        self.setFixedSize(860, 560)
        self.stack = QStackedWidget()

        self.menu_screen = self.build_main_menu()
        self.user_table_screen = self.build_user_table()
        self.locker_status_screen = self.build_locker_status()
        self.locker_selector_screen = self.build_locker_selector()
        self.log_viewer_screen = QWidget()
        self.change_password_screen = AdminChangePassword(self.stack)

        self.stack.addWidget(self.menu_screen)
        self.stack.addWidget(self.user_table_screen)
        self.stack.addWidget(self.locker_status_screen)
        self.stack.addWidget(self.locker_selector_screen)
        self.stack.addWidget(self.log_viewer_screen)
        self.stack.addWidget(self.change_password_screen)

        layout = QVBoxLayout()
        layout.addWidget(self.stack)
        self.setLayout(layout)

    def build_main_menu(self):
        screen = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(30)

        title = QLabel("\U0001F512 HỆ THỐNG QUẢN LÝ TỦ ĐỒ")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: navy;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        grid = QGridLayout()
        grid.setSpacing(30)

        buttons = [
            ("\U0001F464 Quản lý người dùng", lambda: self.stack.setCurrentIndex(1)),
            ("\U0001F4D1 Lịch sử mở tủ", lambda: self.stack.setCurrentIndex(3)),
            ("⚙️ Trạng thái tủ", lambda: self.stack.setCurrentIndex(2)),
            ("\U0001F511 Đổi mật khẩu Admin", lambda: self.stack.setCurrentIndex(5)),
            ("\U0001F4C1 Xuất dữ liệu", self.export_csv),
            ("❌ Thoát", QApplication.quit),
        ]

        for index, (text, handler) in enumerate(buttons):
            btn = QPushButton(text)
            btn.setFixedSize(300, 50)
            btn.clicked.connect(handler)

            if "Thoát" in text:
                btn.setStyleSheet("""
                    QPushButton {
                        font-size: 15px; font-weight: bold; border-radius: 10px;
                        background-color: #dc3545; color: white;
                    }
                    QPushButton:hover { background-color: #b02a37; }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        font-size: 15px; font-weight: bold; border-radius: 10px;
                        background-color: #007BFF; color: white;
                    }
                    QPushButton:hover { background-color: #0056b3; }
                """)

            row = index // 2
            col = index % 2
            grid.addWidget(btn, row, col, alignment=Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title)
        layout.addLayout(grid)
        screen.setLayout(layout)
        return screen

    def build_user_table(self):
        screen = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Thanh tìm kiếm
        search_layout = QHBoxLayout()
        search_layout.setSpacing(10)
        search_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Nhập từ khoá tìm kiếm...")
        self.search_bar.setFixedSize(400, 40)
        self.search_bar.textChanged.connect(self.clear_highlight)

        search_btn = QPushButton("🔎 Tìm kiếm")
        search_btn.setFixedSize(120, 40)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #007BFF;
                color: white;
                font-weight: bold;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        search_btn.clicked.connect(self.perform_search)

        search_layout.addWidget(self.search_bar)
        search_layout.addWidget(search_btn)

        self.result_label = QLabel("")
        self.result_label.setStyleSheet("color: green; font-weight: bold;")

        self.user_table = QTableWidget()
        self.user_table.setColumnCount(7)
        self.user_table.setHorizontalHeaderLabels(["MSSV", "Họ tên", "Email", "ID Thẻ", "ID Vân tay", "Tủ", "Thời gian"])
        self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.user_table.setWordWrap(False)

        # Cho phép chọn nhiều dòng
        self.user_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.user_table.setSelectionMode(QTableWidget.SelectionMode.MultiSelection)

        # Layout cho các nút
        button_layout = QHBoxLayout()
        button_layout.setSpacing(40)
        button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_delete = QPushButton("❌ Xoá")
        btn_delete.setFixedSize(180, 50)
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #b02a37;
            }
        """)
        btn_delete.clicked.connect(self.delete_selected_user)

        btn_back = QPushButton("⬅️ Quay lại")
        btn_back.setFixedSize(180, 50)
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        btn_back.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        button_layout.addWidget(btn_delete)
        button_layout.addWidget(btn_back)

        # Bọc phần nội dung chính (content area)
        content_layout = QVBoxLayout()
        content_layout.setSpacing(20)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        content_layout.addLayout(search_layout)
        content_layout.addWidget(self.result_label)
        content_layout.addWidget(self.user_table)

        content_widget = QWidget()
        content_widget.setLayout(content_layout)
        content_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout.addWidget(content_widget)
        layout.addLayout(button_layout)
        screen.setLayout(layout)

        self.load_user_table()
        return screen

    def load_user_table(self):
        self.user_table.setRowCount(0)
        for row in get_all_users():
            # row = (mssv, fullname, email, rfid_uid, finger_id, locker_id, register_time)
            row_pos = self.user_table.rowCount()
            self.user_table.insertRow(row_pos)

            # Sắp xếp lại thứ tự cột đúng theo header bảng
            ordered_data = [
                row[0],  # MSSV
                row[1],  # Họ tên
                row[2],  # Email
                row[3],  # ID Thẻ
                row[4],  # ID Vân tay
                row[5],  # Tủ
                row[6],  # Thời gian
            ]

            for i, value in enumerate(ordered_data):
                item = QTableWidgetItem(str(value))
                self.user_table.setItem(row_pos, i, item)

    def clear_highlight(self):
        for row in range(self.user_table.rowCount()):
            for col in range(self.user_table.columnCount()):
                self.user_table.item(row, col).setBackground(Qt.GlobalColor.white)
        self.result_label.clear()

    def perform_search(self):
        keyword = self.search_bar.text().strip().lower()
        self.clear_highlight()
        if not keyword:
            self.result_label.setText("Vui lòng nhập từ khoá tìm kiếm!")
            return

        matches = 0
        for row in range(self.user_table.rowCount()):
            row_data = [self.user_table.item(row, col).text().lower() for col in range(self.user_table.columnCount())]
            if any(keyword in cell for cell in row_data):
                for col in range(self.user_table.columnCount()):
                    self.user_table.item(row, col).setBackground(Qt.GlobalColor.yellow)
                matches += 1

        if matches:
            self.result_label.setText(f"Tìm thấy {matches}/{self.user_table.rowCount()} kết quả.")
        else:
            self.result_label.setText("Không tìm thấy kết quả phù hợp!")

    def delete_selected_user(self):
        selected_rows = self.user_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Chưa chọn", "Vui lòng chọn người dùng để xoá.")
            return

        confirm = QMessageBox.question(
            self, "Xác nhận", 
            f"Bạn có chắc chắn muốn xoá {len(selected_rows)} người dùng đã chọn?", 
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            any_failed = False
            for row in selected_rows:
                mssv = self.user_table.item(row.row(), 0).text()
                success, message = delete_selected_user(mssv)
                if not success:
                    any_failed = True
                    QMessageBox.critical(self, "Lỗi", message)
                else:
                    print(message)

            self.load_user_table()

            if not any_failed:
                QMessageBox.information(self, "Thành công", "Đã xoá người dùng thành công.")


    def build_locker_status(self):
        screen = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Bảng trạng thái tủ
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["Tủ", "Trạng thái", "Gán cho MSSV", "Cập nhật cuối"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setWordWrap(False)
        table.setFixedHeight(450)

        for row in get_all_lockers():
            row_pos = table.rowCount()
            table.insertRow(row_pos)
            for i, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                table.setItem(row_pos, i, item)

        # Nút Quay lại
        btn_back = QPushButton("⬅️ Quay lại")
        btn_back.setFixedSize(180, 50)
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        btn_back.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        layout.addWidget(table)
        layout.addWidget(btn_back, alignment=Qt.AlignmentFlag.AlignCenter)
        screen.setLayout(layout)
        return screen

    def build_locker_selector(self):
        screen = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(30)

        # Tiêu đề to hơn, rõ nét hơn
        label = QLabel("📦 CHỌN TỦ ĐỂ XEM LỊCH SỬ")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("font-weight: bold; font-size: 24px; color: navy;")

        # Bố cục lưới cho các nút tủ
        grid = QGridLayout()
        grid.setSpacing(30)  # tăng khoảng cách giữa các nút

        for i in range(15):
            btn = QPushButton(f"Tủ {i+1}")
            btn.setFixedSize(90, 90)
            btn.setStyleSheet("""
                QPushButton {
                    border-radius: 45px;
                    background-color: #007bff;
                    color: white;
                    font-weight: bold;
                    font-size: 16px;
                }
                QPushButton:hover {
                    background-color: #0056b3;
                }
            """)
            btn.clicked.connect(lambda _, lid=i+1: self.show_log_for_locker(lid))
            grid.addWidget(btn, i // 5, i % 5, alignment=Qt.AlignmentFlag.AlignCenter)

        # Nút quay lại
        btn_back = QPushButton("⬅️ Quay lại")
        btn_back.setFixedSize(180, 50)
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        btn_back.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        layout.addWidget(label)
        layout.addLayout(grid)
        layout.addWidget(btn_back, alignment=Qt.AlignmentFlag.AlignCenter)
        screen.setLayout(layout)
        return screen

    def show_log_for_locker(self, locker_id):
        screen = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label = QLabel(f"📄 Lịch sử mở tủ {locker_id}")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("font-weight: bold; font-size: 24px; color: navy;")

        self.log_table = QTableWidget()
        self.log_table.setColumnCount(2)
        self.log_table.setHorizontalHeaderLabels(["MSSV", "Thời gian mở"])
        self.log_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.log_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.log_table.setSelectionMode(QTableWidget.SelectionMode.MultiSelection)
        self.log_table.setFixedHeight(400)

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, mssv, access_time FROM locker_access_log WHERE locker_id = ? ORDER BY access_time DESC", (locker_id,))
        self.history_data = cursor.fetchall()  # lưu toàn bộ dữ liệu
        conn.close()

        self.log_table.setRowCount(len(self.history_data))
        for row_pos, (log_id, mssv, access_time) in enumerate(self.history_data):
            self.log_table.setItem(row_pos, 0, QTableWidgetItem(str(mssv)))
            self.log_table.setItem(row_pos, 1, QTableWidgetItem(str(access_time)))

        # Tạo layout cho 2 nút bấm dưới cùng
        button_layout = QHBoxLayout()
        button_layout.setSpacing(40)
        button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_back = QPushButton("⬅️ Quay lại chọn tủ")
        btn_back.setFixedSize(180, 50)
        btn_back.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        btn_back.clicked.connect(lambda: self.stack.setCurrentIndex(3))

        btn_delete = QPushButton("🗑️ Xoá")
        btn_delete.setFixedSize(180, 50)
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                font-weight: bold;
                border-radius: 10px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #b02a37;
            }
        """)
        btn_delete.clicked.connect(lambda: self.delete_selected_logs(locker_id))

        button_layout.addWidget(btn_back)
        button_layout.addWidget(btn_delete)

        layout.addWidget(label)
        layout.addWidget(self.log_table)
        layout.addLayout(button_layout)

        screen.setLayout(layout)

        self.stack.removeWidget(self.log_viewer_screen)
        self.log_viewer_screen = screen
        self.stack.insertWidget(4, self.log_viewer_screen)
        self.stack.setCurrentIndex(4)

    def delete_selected_logs(self, locker_id):
        selected_rows = self.log_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Chưa chọn dòng", "Vui lòng chọn ít nhất một dòng để xoá.")
            return

        confirm = QMessageBox.question(self, "Xác nhận", f"Bạn chắc chắn muốn xoá {len(selected_rows)} bản ghi?", 
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            for row in selected_rows:
                log_data = self.history_data[row.row()]
                log_id = log_data[0]  # id nằm ở vị trí 0
                cursor.execute("DELETE FROM locker_access_log WHERE id = ?", (log_id,))
            conn.commit()
            conn.close()

            # Sau khi xoá xong: load lại giao diện
            self.show_log_for_locker(locker_id)

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Xuất CSV", "du_lieu.csv", "CSV Files (*.csv)")
        if not path:
            return
        data = get_all_users()
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["MSSV", "Họ tên", "Email", "ID Thẻ", "ID Vân tay", "Tủ", "Thời gian"])
            writer.writerows(data)
        QMessageBox.information(self, "Thành công", f"Đã lưu vào: {path}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AdminPanelWindow()
    window.show()
    sys.exit(app.exec())