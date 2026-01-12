from PyQt6.QtWidgets import QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QApplication, QStackedWidget, QSpacerItem, QSizePolicy
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
import sys

class AdminMenu(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setup_ui()

    def setup_ui(self):
        outer_layout = QVBoxLayout(self) # Đã thêm self vào đây
        outer_layout.setSpacing(15) # Tăng khoảng cách giữa các widget lên 25
        outer_layout.setContentsMargins(50, 50, 50, 50) # Tăng lề tổng thể
        # Thêm một stretch ở đầu để đẩy nội dung xuống
        outer_layout.addStretch(1)
        # ----- TIÊU ĐỀ (LÊN TRÊN) -----
        title = QLabel("🔧 CHỨC NĂNG ADMIN")
        title.setStyleSheet("font-size: 36px; font-weight: bold; color: #001F8B;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout.addWidget(title)

        # ----- QR CODE -----
        outer_layout_QR = QVBoxLayout()
        outer_layout_QR.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout_QR.setSpacing(7)

        title_QR = QLabel("🔗 SmartLocker Admin Portal")
        title_QR.setStyleSheet("font-size: 24px; font-weight: bold; color: #001F8B;")
        title_QR.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout_QR.addWidget(title_QR)

        self.qr_label = QLabel()
        pixmap = QPixmap("flask_qr.png")
        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                200, 200,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        self.qr_label.setPixmap(pixmap)
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer_layout_QR.addWidget(self.qr_label)

        outer_layout.addLayout(outer_layout_QR)

        # ----- STYLE NÚT -----
        admin_button_style = """
            QPushButton {
                font-size: 24px;
                font-weight: bold;
                border-radius: 10px;
                padding: 15px 30px;
                background-color: #e61e51;
                color: white;
                border: 5px solid #c21844;
                border-bottom: 10px solid #a2103a;
            }
            QPushButton:hover {
                background-color: #f3386a;
                border-bottom: 10px solid #c21844;
            }
            QPushButton:pressed {
                background-color: #c21844;
                border-bottom: 10px solid #a2103a;
                padding-top: 17px;
            }
        """

        back_button_style = """
            QPushButton {
                font-size: 24px;
                font-weight: bold;
                border-radius: 10px;
                padding: 15px 30px;
                background-color: #6c757d;
                color: white;
                border: 5px solid #5a6268;
                border-bottom: 10px solid #343a40;
            }
            QPushButton:hover {
                background-color: #7a8288;
                border-bottom: 10px solid #5a6268;
            }
            QPushButton:pressed {
                background-color: #5a6268;
                border-bottom: 10px solid #343a40;
                padding-top: 17px;
            }
        """

        # ----- HÀNG 2 NÚT -----
        button_row_layout = QHBoxLayout()
        button_row_layout.setSpacing(30)
        button_row_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.register_btn = QPushButton("⤷ Đăng ký")
        self.register_btn.setFixedSize(200, 80)
        self.register_btn.setStyleSheet(admin_button_style)
        self.register_btn.clicked.connect(self.goto_register)
        
        self.open_btn = QPushButton("Open")
        self.open_btn.setFixedSize(200, 80)
        self.open_btn.setStyleSheet(admin_button_style)
        self.open_btn.clicked.connect(self.goto_open_special)

        button_row_layout.addWidget(self.register_btn)
        button_row_layout.addWidget(self.open_btn)
        outer_layout.addLayout(button_row_layout)

        # ----- NÚT QUAY LẠI (sát lên chút) -----
        # Thêm spacer phía trên để đẩy nút lên gần các nút trên
       

        self.back_btn = QPushButton("⬅ Quay lại")
        self.back_btn.setFixedSize(200, 80)
        self.back_btn.setStyleSheet(back_button_style)
        self.back_btn.clicked.connect(self.goto_back)
        outer_layout.addWidget(self.back_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        outer_layout.addItem(QSpacerItem(20, 5, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        self.setLayout(outer_layout)
        # Thêm một stretch ở đầu để đẩy nội dung xuống
        outer_layout.addStretch(1)
    def goto_register(self):
        self.stacked_widget.setCurrentIndex(7)

    def goto_open_special(self):
        self.stacked_widget.setCurrentIndex(11)

    def goto_back(self):
        self.stacked_widget.setCurrentIndex(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Tạo stacked widget giả để test
    stacked_widget = QStackedWidget()
    admin_menu = AdminMenu(stacked_widget)
    stacked_widget.addWidget(admin_menu)

    stacked_widget.resize(600, 400)
    stacked_widget.show()

    sys.exit(app.exec())
