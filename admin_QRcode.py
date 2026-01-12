import sys
import qrcode
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt6.QtGui import QPixmap, QImage, QFont
from PyQt6.QtCore import Qt
from io import BytesIO


class QRCodeApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Viewer")
        self.setGeometry(100, 100, 400, 400)  # Tăng chiều cao để chứa QR + text

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # Tạo Label cho QR code
        self.qr_label = QLabel(self)
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Tạo Label cho text
        self.text_label = QLabel(self)
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))

        self.layout.addWidget(self.qr_label)
        self.layout.addWidget(self.text_label)

        # Load nội dung
        self.generate_qr("http://127.0.0.1:5050/login", "Smart Locker Web Manager")

    def generate_qr(self, data, text):
        """Hàm tạo QR code và hiển thị"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,  # Tăng kích thước ô vuông để QR code to hơn
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # ---- LƯU FILE QR CODE ----
        img.save("flask_qr.png")

        buffer = BytesIO()
        img.save(buffer, format="PNG")
        qimage = QImage.fromData(buffer.getvalue())

        pixmap = QPixmap.fromImage(qimage)
        self.qr_label.setPixmap(pixmap.scaled(300, 300, Qt.AspectRatioMode.KeepAspectRatio))  # QR to hơn
        self.text_label.setText(text)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QRCodeApp()
    window.show()
    sys.exit(app.exec())
