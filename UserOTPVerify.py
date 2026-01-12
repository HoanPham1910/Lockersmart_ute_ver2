from PyQt6.QtWidgets import QWidget, QLineEdit, QVBoxLayout, QSizePolicy
from custom_keyboard import CustomKeyboard
class UserOTPVerify(QWidget):
    def __init__(self, stacked_widget, keyboard):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.keyboard = keyboard  # ✅ gán vào self
        self.setup_ui()
        
        # Bàn phím
        keyboard = CustomKeyboard()
        keyboard.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        keyboard.setMaximumHeight(300)

        stacked_widget.keyboard = keyboard

    def setup_ui(self):
        layout = QVBoxLayout(self)
        self.otp_input = QLineEdit()
        layout.addWidget(self.otp_input)

        # Kết nối bàn phím overlay
        self.otp_input.focused.connect(self.show_keyboard)
        
    def show_keyboard(self, widget):
        self.keyboard.set_target_input(widget)
        self.keyboard.show()

    def clear_all_fields(self):
        self.otp_input.clear()
