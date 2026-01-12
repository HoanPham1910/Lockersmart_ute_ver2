from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import pyqtSignal, Qt
from select_1 import Ui_user_select


class UserSelectWindow(QtWidgets.QWidget):
    input_focused = pyqtSignal(object)

    def __init__(self, stacked_widget=None):
        super().__init__()
        self.stacked_widget = stacked_widget

        self.ui = Ui_user_select()
        self.ui.setupUi(self)

        # ===== KHAI BÁO NÚT =====
        self.bt_borrow = self.ui.bt_borrow
        self.bt_return = self.ui.bt_return
        self.bt_back_1 = self.ui.bt_back_1     # <--- nút back

        # ===== SET KÍCH THƯỚC NÚT BẰNG NHAU =====
        self.bt_borrow.setFixedSize(212, 86)
        self.bt_return.setFixedSize(212, 86)
        # ===== 2 NÚT CẠNH NHAU (MƯỢN + TRẢ) =====
        btn_h = QHBoxLayout()
        btn_h.addStretch()
        btn_h.addWidget(self.bt_borrow)
        btn_h.addSpacing(30)
        btn_h.addWidget(self.bt_return)
        btn_h.addStretch()

        # ===== THÊM HÌNH ẢNH =====
        image_label = QLabel()
        pixmap = QPixmap("QR_wed_code.png")
        
        # Tùy chỉnh kích thước ảnh (tùy theo nhu cầu)
        if not pixmap.isNull():
            scaled_pixmap = pixmap.scaledToWidth(450, Qt.TransformationMode.SmoothTransformation)
            image_label.setPixmap(scaled_pixmap)
        else:
            image_label.setText("Image not found")
        
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # ===== NÚT BACK GÓC PHẢI DƯỚI =====
        back_h = QHBoxLayout()
        back_h.addStretch()                # đẩy nút sang phải
        back_h.addWidget(self.bt_back_1)   # nút back nằm bên phải

        # ===== LAYOUT TỔNG =====
        layout = QVBoxLayout()
        layout.addStretch()
        layout.addLayout(btn_h)
        layout.addSpacing(20)              # khoảng cách giữa nút và ảnh
        layout.addWidget(image_label)      # thêm ảnh
        layout.addStretch()
        layout.addLayout(back_h)           # thêm hàng dưới

        self.setLayout(layout)

        # ===== EVENT =====
        self.bt_borrow.clicked.connect(self.handle_borrow)
        self.bt_return.clicked.connect(self.handle_return)
        self.bt_back_1.clicked.connect(self.handle_back)

    def handle_borrow(self):
        if self.stacked_widget:
            self.stacked_widget.setCurrentIndex(15)
        print("Bạn đã nhấn MƯỢN ĐỒ")

    def handle_return(self):
        if self.stacked_widget:
            self.stacked_widget.setCurrentIndex(17)
        print("Bạn đã nhấn TRẢ ĐỒ")

    def handle_back(self):
        if self.stacked_widget:
            self.stacked_widget.setCurrentIndex(0)
        print("Bạn đã nhấn BACK")


# ---- Test chạy ----
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)

    window = UserSelectWindow()
    window.show()

    sys.exit(app.exec())