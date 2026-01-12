from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QPushButton, QGridLayout, QMessageBox, QHBoxLayout
)
from PyQt6.QtCore import Qt
from locker_opener import open_locker  # Thêm để mở tủ thật
import sqlite3

DB_PATH = "locker_system.db"

def get_all_lockers():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT locker_id, status FROM lockers ORDER BY locker_id")
    data = cursor.fetchall()
    conn.close()
    return data

class AdminLockerOpen(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()
        self.showFullScreen()  # Fullscreen

    def setup_ui(self):
        # Layout ngoài để căn giữa toàn bộ nội dung
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout.addStretch(1)
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setSpacing(40)

        title = QLabel("Mở tủ thủ công (dành cho Admin)")
        title.setStyleSheet("font-size: 48px; font-weight: bold; color: black;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("🟥: đang sử dụng     🟩: còn trống")
        subtitle.setStyleSheet("font-size: 32px; font-weight: bold; color: gray;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.grid = QGridLayout()
        self.grid.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.grid.setHorizontalSpacing(25)
        self.grid.setVerticalSpacing(20)
        self.grid.setContentsMargins(10, 10, 10, 10)

        self.load_lockers()  # Lần đầu gọi khi khởi tạo

        grid_wrapper = QHBoxLayout()
        grid_wrapper.addStretch()
        grid_wrapper.addLayout(self.grid)
        grid_wrapper.addStretch()

        back_btn = QPushButton("⬅ Quay lại")
        back_btn.setFixedSize(250, 100)
        back_btn.setStyleSheet("""
            QPushButton {
                font-size: 36px;
                font-weight: bold;
                border-radius: 20px;
                background-color: #6c757d;
                color: white;
            }
            QPushButton:hover {
                background-color: #343a40;
            }
            QPushButton:pressed {
                background-color: #23272b;
            }
        """)
        back_btn.clicked.connect(self.goto_back)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(grid_wrapper)
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        outer_layout.addLayout(layout)
        outer_layout.addStretch(1)
    def load_lockers(self):
        # Xoá các nút cũ trước khi tạo mới
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        lockers = get_all_lockers()
        for i, (locker_id, status) in enumerate(lockers):
            color = "green" if status == "available" else "red"
            btn = QPushButton(f"Tủ {locker_id}")
            btn.setFixedSize(200, 100)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    font-weight: bold;
                    font-size: 32px;
                    border-radius: 25px;
                    text-align: center;
                }}
            """)
            btn.clicked.connect(lambda _, lid=locker_id: self.open_locker(lid))
            self.grid.addWidget(btn, i // 5, i % 5)

    def showEvent(self, event):
        self.load_lockers()  # Cập nhật lại trạng thái tủ mỗi khi hiện giao diện
        super().showEvent(event)

    def open_locker(self, locker_id):
        try:
            QMessageBox.information(self, "Mở tủ", f"Đã mở tủ số {locker_id}.")
            open_locker(locker_id)  
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không mở được tủ {locker_id}:\n{e}")

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(6)
