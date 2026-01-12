from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer
import sqlite3

DB_PATH = "locker_system.db"

def get_locker_usage_text():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM lockers WHERE status = 'in_use'")
        used = cursor.fetchone()[0]
        conn.close()
        return f"Số tủ đã sử dụng: {used}/15"
    except:
        return "Không thể đọc trạng thái tủ"

class WelcomeScreen(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(60, 40, 60, 40)
        main_layout.addStretch(1)
        
        content_frame = QFrame()
        content_frame.setMaximumWidth(1000)
        content_layout = QVBoxLayout(content_frame)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignCenter) 
        content_layout.setSpacing(40)
        content_layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("🔐 Makerspace Locker")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 42px; font-weight: bold; color: navy;")
        content_layout.addWidget(title)

        self.usage_label = QLabel(get_locker_usage_text())
        self.usage_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.usage_label.setStyleSheet("color: gray; font-size: 24px;")
        content_layout.addWidget(self.usage_label)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_usage_label)
        self.timer.start(2000)

        btn_layout = QHBoxLayout()
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_layout.setSpacing(10)

        # Style nút cập nhật
        button_style = """
            QPushButton {
                font-size: 36px;
                font-weight: bold;
                border-radius: 20px;
                padding: 20px 40px;
                color: white;
            }
            QPushButton#userButton {
                background-color: #007BFF;
                border: 8px solid #0056b3;
                border-bottom: 16px solid #004494;
            }
            QPushButton#userButton:hover {
                background-color: #339CFF;
                border-bottom: 12px solid #004494;
            }
            QPushButton#userButton:pressed {
                background-color: #0056b3;
                border-bottom: 8px solid #004494;
                padding-top: 34px;
            }
            QPushButton#adminButton {
                background-color: #e91e63;
                border: 8px solid #c2185b;
                border-bottom: 16px solid #a31545;
            }
            QPushButton#adminButton:hover {
                background-color: #f3386a;
                border-bottom: 12px solid #a31545;
            }
            QPushButton#adminButton:pressed {
                background-color: #c2185b;
                border-bottom: 8px solid #a31545;
                padding-top: 34px;
            }
        """

        user_btn = QPushButton("User")
        user_btn.setObjectName("userButton")
        user_btn.setMinimumSize(200, 100)
        user_btn.setStyleSheet(button_style)
        user_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        user_btn.clicked.connect(self.goto_user)

        admin_btn = QPushButton("Admin")
        admin_btn.setObjectName("adminButton")
        admin_btn.setMinimumSize(200, 100)
        admin_btn.setStyleSheet(button_style)
        admin_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        admin_btn.clicked.connect(self.goto_admin)

        btn_layout.addWidget(user_btn)
        btn_layout.addWidget(admin_btn)

        content_layout.addLayout(btn_layout)
        main_layout.addWidget(content_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addStretch(1)

        self.setLayout(main_layout)

    def update_usage_label(self):
        self.usage_label.setText(get_locker_usage_text())

    def goto_user(self):
        self.stacked_widget.setCurrentIndex(2)

    def goto_admin(self):
        self.stacked_widget.setCurrentIndex(5)

