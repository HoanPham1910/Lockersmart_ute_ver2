from PyQt6.QtWidgets import (
    QApplication, QStackedWidget, QVBoxLayout, QWidget, QSizePolicy, QScrollArea, QPushButton
)
from PyQt6.QtCore import Qt, QTimer
import sys
from welcome_screen import WelcomeScreen
from user_auth_method_select import UserAuthMethodSelect
from user_mssv_input import UserMSSVInput
from user_otp_verify import UserOTPVerify
from user_rfid_login import UserRFIDLogin
from admin_password import AdminPassword
from admin_menu import AdminMenu
from admin_register_info import AdminRegisterInfo
from admin_register_otp import AdminRegisterOTP
from rfid_register import RFIDRegister
from admin_locker_select import AdminLockerSelect
from admin_locker_open import AdminLockerOpen
from admin_fingerprint_register import UserFingerprintRegister
from user_fingerprint_login import UserFingerprintLogin
from user_menu import UserFunctionWindow
from custom_keyboard import CustomKeyboard


class CustomStackedWidget(QStackedWidget):
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.showNormal()
        else:
            super().keyPressEvent(event)

def main():
    app = QApplication(sys.argv)
    
    # Load style
    try:
        with open("style.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except Exception as e:
        print(f"[LỖI] Không thể load style.qss: {e}")
        
    # Bàn phím
    keyboard = CustomKeyboard()
    keyboard.setFixedWidth(1000)
    keyboard.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
    keyboard.setMaximumHeight(300)

    # Stack chính
    stacked_widget = CustomStackedWidget()
    stacked_widget.setObjectName("stacked_widget")
    stacked_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    stacked_widget.keyboard = keyboard

    # Tạo các trang
    welcome_screen = WelcomeScreen(stacked_widget)
    user_auth_method_select = UserAuthMethodSelect(stacked_widget)
    user_mssv_input = UserMSSVInput(stacked_widget)
    user_otp_verify = UserOTPVerify(stacked_widget)
    user_rfid_login = UserRFIDLogin(stacked_widget)
    admin_password = AdminPassword(stacked_widget)
    admin_menu = AdminMenu(stacked_widget)  
    admin_register_info = AdminRegisterInfo(stacked_widget)
    admin_register_otp = AdminRegisterOTP(stacked_widget)
    rfid_register = RFIDRegister(stacked_widget)
    admin_locker_select = AdminLockerSelect(stacked_widget)
    admin_locker_open = AdminLockerOpen(stacked_widget)
    fingerprint_register = UserFingerprintRegister(stacked_widget)
    fingerprint_login = UserFingerprintLogin(stacked_widget)
    user_function_window = UserFunctionWindow(stacked_widget)

    # Gói user_mssv_input
    mssv_container = QWidget()
    mssv_layout = QVBoxLayout(mssv_container)
    mssv_layout.setContentsMargins(0, 0, 0, 0)
    mssv_layout.addWidget(user_mssv_input)

    # Gói admin_register_info
    admin_container = QWidget()
    admin_layout = QVBoxLayout(admin_container)
    admin_layout.setContentsMargins(0, 0, 0, 0)
    admin_layout.addWidget(admin_register_info)
    
    # Kết nối tín hiệu cho bàn phím (chỉ cho những class có signal input_focused)
    if hasattr(admin_register_info, "input_focused"):
        admin_register_info.input_focused.connect(keyboard.set_target_input)
    
    if hasattr(admin_password, "input_focused"):
        admin_password.input_focused.connect(keyboard.set_target_input)
    
    if hasattr(admin_register_otp, "input_focused"):
        admin_register_otp.input_focused.connect(keyboard.set_target_input)

    if hasattr(admin_locker_select, "input_focused"):
        admin_locker_select.input_focused.connect(keyboard.set_target_input)

    if hasattr(user_auth_method_select, "input_focused"):
        user_auth_method_select.input_focused.connect(keyboard.set_target_input)
    # Thêm vào stack
    stacked_widget.addWidget(welcome_screen)           # 0
    stacked_widget.addWidget(user_auth_method_select)  # 1
    stacked_widget.addWidget(mssv_container)           # 2
    stacked_widget.addWidget(user_otp_verify)          # 3
    stacked_widget.addWidget(user_rfid_login)          # 4
    stacked_widget.addWidget(admin_password)           # 5
    stacked_widget.addWidget(admin_menu)               # 6
    stacked_widget.addWidget(admin_container)          # 7
    stacked_widget.addWidget(admin_register_otp)       # 8
    stacked_widget.addWidget(rfid_register)            # 9
    stacked_widget.addWidget(admin_locker_select)      # 10
    stacked_widget.addWidget(admin_locker_open)        # 11
    stacked_widget.addWidget(fingerprint_register)     # 12
    stacked_widget.addWidget(fingerprint_login)        # 13
    stacked_widget.addWidget(user_function_window)     # 14

    # Scroll cho stacked_widget
    scroll_area = QScrollArea()
    scroll_area.setWidgetResizable(True)
    scroll_area.setWidget(stacked_widget)

    # Hàm cuộn giữa
    def center_scroll():
        # Cuộn dọc vào giữa
        vbar = scroll_area.verticalScrollBar()
        middle_v = (vbar.maximum() - vbar.minimum()) // 2
        vbar.setValue(middle_v)

        # Cuộn ngang vào giữa
        hbar = scroll_area.horizontalScrollBar()
        middle_h = (hbar.maximum() - hbar.minimum()) // 2
        hbar.setValue(middle_h)

    # Xử lý khi đổi trang
    def on_page_changed(index):
        pages_with_keyboard = (1, 2, 3, 5, 7, 8, 10)

        # Chỉ hiện nút, không tự bật bàn phím
        if index in pages_with_keyboard:
            toggle_keyboard_btn.show()   # chỉ hiện nút
            keyboard.hide()               # bàn phím mặc định tắt
        else:
            keyboard.hide()
            toggle_keyboard_btn.hide()
        
        reset_map = {
            2: user_mssv_input,
            3: user_otp_verify,
            4: user_rfid_login,
            5: admin_password,
            7: admin_register_info,
            8: admin_register_otp,
            9: rfid_register,
            10: admin_locker_select,
            12: fingerprint_register,
            13: fingerprint_login,
        }
        if index in reset_map:
            if hasattr(reset_map[index], "clear_all_fields"):
                reset_map[index].clear_all_fields()
            elif hasattr(reset_map[index], "refresh_locker_status"):
                reset_map[index].refresh_locker_status()

        # ✅ Mỗi khi đổi trang → cuộn giữa
        QTimer.singleShot(50, center_scroll)

    stacked_widget.currentChanged.connect(on_page_changed)
    keyboard.hide()
    
    # Layout chính
    root = QWidget()
    root_layout = QVBoxLayout(root)
    root_layout.setContentsMargins(0, 0, 0, 0)
    root_layout.setSpacing(20)
    root_layout.addWidget(scroll_area, stretch=3)  # phần nội dung có scroll

    # --- Nút bật/tắt bàn phím ---
    toggle_keyboard_btn = QPushButton("Bật/Tắt Bàn Phím")
    toggle_keyboard_btn.setFixedHeight(50)
    toggle_keyboard_btn.setStyleSheet("""
        QPushButton {   
            font-size: 20px;
            font-weight: bold;  
            background-color: #0078d7;
            color: white;
            border-radius: 10px;
        }
        QPushButton:hover {
            background-color: #005a9e;
        }
    """)
    def toggle_keyboard():
        if keyboard.isVisible():
            keyboard.hide()
        else:
            keyboard.show()
    toggle_keyboard_btn.clicked.connect(toggle_keyboard)
    toggle_keyboard_btn.hide()
    root_layout.addWidget(toggle_keyboard_btn, alignment=Qt.AlignmentFlag.AlignHCenter)
    root_layout.addWidget(keyboard, stretch=1, alignment=Qt.AlignmentFlag.AlignHCenter)
    
    root.setWindowFlags(Qt.WindowType.FramelessWindowHint)
    root.setWindowTitle("TỦ ĐỒ THÔNG MINH")
    root.showFullScreen()

    # ✅ Lúc mở app → cuộn giữa
    QTimer.singleShot(100, center_scroll)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()