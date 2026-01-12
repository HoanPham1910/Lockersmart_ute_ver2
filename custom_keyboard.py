from PyQt6.QtWidgets import QWidget, QPushButton, QVBoxLayout, QGridLayout, QApplication, QStackedLayout, QSizePolicy, QHBoxLayout, QSpacerItem
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont

class CustomKeyboard(QWidget):
    """
    Bàn phím ảo tùy chỉnh với ba chế độ: số, chữ thường và chữ hoa.
    Sử dụng QStackedLayout để chuyển đổi chế độ nhanh chóng và CSS cụ thể.
    Layout của bàn phím chữ cái được cấu trúc lại để linh hoạt hơn.
    """
    input_focused = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self.target_input = None
        self.is_shift_on = False
        self.screen_geometry = QApplication.primaryScreen().geometry()
        self.screen_width = self.screen_geometry.width()
        
        # Kích thước nút tiêu chuẩn (chữ, số)
        self.button_size = int((self.screen_width * 0.9) / 11)
        # Kích thước nút lớn hơn (chức năng)
        self.button_size_large = int(self.button_size * 1.5)

        self.font_size = int((self.button_size * 0.5))
        self.setFont(QFont("Arial", self.font_size, QFont.Weight.Bold))

        # Sử dụng các bộ chọn CSS cụ thể hơn để tránh xung đột với style.qss
        self.setStyleSheet("""
            /* Định dạng chung cho tất cả các nút bàn phím */
            QPushButton[objectName^="key_"] {
                background-color: #f5f5f5;
                color: black;
                border: 2px solid black;
                border-radius: 1px;
                text-align: left; /* CĂN LỀ TRÁI CHO CHỮ */
                padding-left: 8px; /* THÊM KHOẢNG TRỐNG */
            }
            QPushButton[objectName^="key_"]:hover {
                background-color: #e0e0e0;
            }
            QPushButton[objectName^="key_"]:pressed {
                background-color: #d0d0d0;
            }

            /* Định dạng riêng cho các nút chức năng */
            QPushButton#key_back,
            QPushButton#key_mode_switch {
                font-size: 16px;
                font-weight: normal;
                background-color: #8a2be2;
                color: white;
                text-align: center; /* GIỮ CĂN GIỮA CHO NÚT CHỨC NĂNG */
                padding-left: 0px;
            }
            QPushButton#key_shift {
                font-size: 16px;
                font-weight: normal;
                background-color: #f0ad4e;
                color: black;
                text-align: center; /* GIỮ CĂN GIỮA */
                padding-left: 0px;
            }
            QPushButton#key_shift_active {
                background-color: #e59400;
                color: white;
            }
            QPushButton#key_space {
                background-color: #e0e0e0;
            }

            /* Định dạng cho các nút số và chữ cái thông thường */
            QPushButton#key_number, QPushButton#key_letter {
                font-weight: bold;
                font-size: 18px;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.addStretch(1)
        self.stacked_layout = QStackedLayout()
        
        self.keyboard_number = self.create_number_keyboard()
        self.keyboard_letter = self.create_letter_keyboard()
        
        self.stacked_layout.addWidget(self.keyboard_number)
        self.stacked_layout.addWidget(self.keyboard_letter)
        
        main_layout.addLayout(self.stacked_layout)
        main_layout.addStretch(1)
    def create_number_keyboard(self):
        keyboard_widget = QWidget()
        grid = QGridLayout(keyboard_widget)
        grid.setSpacing(5)

        keys = [
            ["           1", "           2", "           3","           @"],
            ["           4", "           5", "           6","           ."],
            ["           7", "           8", "           9","           #"],
            ["Back", "          0","@sv", "ABC"]
        ]
        
        for r, row in enumerate(keys):
            for c, key in enumerate(row):
                btn = QPushButton(key)
                
                # Cập nhật kích thước nút dựa trên nội dung
                if key in ["ABC", "Back"]:
                    btn.setFixedSize(self.button_size_large, self.button_size)
                else:
                    btn.setFixedSize(self.button_size, self.button_size)
                
                if key == "Back":
                    btn.setObjectName("key_back")
                    btn.clicked.connect(self.handle_backspace)
                elif key == "ABC":
                    btn.setObjectName("key_mode_switch")
                    btn.clicked.connect(self.toggle_mode)
                elif key == "@sv":
                    btn.setObjectName("key_letter")
                    btn.clicked.connect(lambda checked, k="@student.hcmute.edu.vn": self.handle_key(k))
                else:
                    btn.setObjectName("key_number")
                    btn.clicked.connect(lambda checked, k=key: self.handle_key(k))
                
                grid.addWidget(btn, r, c, alignment=Qt.AlignmentFlag.AlignCenter)
        
        return keyboard_widget

    def create_letter_keyboard(self):
        keyboard_widget = QWidget()
        v_layout = QVBoxLayout(keyboard_widget)
        v_layout.setSpacing(5)
        v_layout.setContentsMargins(0, 0, 0, 0)
        
        letter_keys_layout = [
            ["      q", "      w", "      e", "      r", "      t", "      y", "      u", "      i", "      o", "      p"],
            ["      a", "      s", "      d", "      f", "      g", "      h", "      j", "      k", "      l"],
            ["      z", "      x", "      c", "      v", "      b", "      n", "      m"]
        ]

        # Hàng 1 (q-p)
        h_layout_row1 = QHBoxLayout()
        h_layout_row1.setSpacing(5)
        for key in letter_keys_layout[0]:
            btn = QPushButton(key)
            btn.setFixedSize(self.button_size, self.button_size)
            btn.setObjectName("key_letter")
            btn.clicked.connect(lambda checked, k=key: self.handle_key(k))
            h_layout_row1.addWidget(btn)
        h_layout_row1.addStretch(1) 
        v_layout.addLayout(h_layout_row1)

        # Hàng 2 (a-l) - không còn spacer, căn lề trái
        h_layout_row2 = QHBoxLayout()
        h_layout_row2.setSpacing(5)
        for key in letter_keys_layout[1]:
            btn = QPushButton(key)
            btn.setFixedSize(self.button_size, self.button_size)
            btn.setObjectName("key_letter")
            btn.clicked.connect(lambda checked, k=key: self.handle_key(k))
            h_layout_row2.addWidget(btn)
        h_layout_row2.addStretch(1) 
        v_layout.addLayout(h_layout_row2)

        # Hàng 3 (z-m) - có nút Shift
        h_layout_row3 = QHBoxLayout()
        h_layout_row3.setSpacing(5)
        self.shift_btn = QPushButton("Shift")
        self.shift_btn.setFixedSize(self.button_size_large, self.button_size)
        self.shift_btn.setObjectName("key_shift")
        self.shift_btn.clicked.connect(self.toggle_shift)
        h_layout_row3.addWidget(self.shift_btn)
        for key in letter_keys_layout[2]:
            btn = QPushButton(key)
            btn.setFixedSize(self.button_size, self.button_size)
            btn.setObjectName("key_letter")
            btn.clicked.connect(lambda checked, k=key: self.handle_key(k))
            h_layout_row3.addWidget(btn)
        h_layout_row3.addStretch(1) 
        v_layout.addLayout(h_layout_row3)
        
        # Hàng 4 (chức năng)
        h_layout_row4 = QHBoxLayout()
        h_layout_row4.setSpacing(5)

        back_btn = QPushButton(" Back")
        back_btn.setObjectName("key_back")
        back_btn.setFixedSize(self.button_size_large, self.button_size)
        back_btn.clicked.connect(self.handle_backspace)
        h_layout_row4.addWidget(back_btn)

        space_btn = QPushButton("                                            Space")
        space_btn.setObjectName("key_space")
        # Kích thước nút Space được tính toán để phù hợp với bố cục
        space_btn_width = (self.screen_width * 0.9) - (self.button_size_large * 2) - 15
        space_btn.setFixedSize(int(space_btn_width), self.button_size)
        space_btn.clicked.connect(lambda: self.handle_key(" "))
        h_layout_row4.addWidget(space_btn)
        
        mode_btn = QPushButton("   123")
        mode_btn.setObjectName("key_mode_switch")
        mode_btn.setFixedSize(self.button_size_large, self.button_size)
        mode_btn.clicked.connect(self.toggle_mode)
        h_layout_row4.addWidget(mode_btn)

        v_layout.addLayout(h_layout_row4)

        return keyboard_widget

    def set_target_input(self, widget):
        self.target_input = widget

    def toggle_mode(self):
        current_index = self.stacked_layout.currentIndex()
        if current_index == 0:
            self.stacked_layout.setCurrentIndex(1)
        else:
            self.stacked_layout.setCurrentIndex(0)
    
    def toggle_shift(self):
        self.is_shift_on = not self.is_shift_on
        if self.is_shift_on:
            self.shift_btn.setObjectName("key_shift_active")
            self.shift_btn.setStyleSheet(self.styleSheet())
        else:
            self.shift_btn.setObjectName("key_shift")
            self.shift_btn.setStyleSheet(self.styleSheet())
            
        for btn in self.keyboard_letter.findChildren(QPushButton, "key_letter"):
            current_text = btn.text()
            if self.is_shift_on:
                btn.setText(current_text.upper())
            else:
                btn.setText(current_text.lower())
    
    def handle_backspace(self):
        if self.target_input:
            self.target_input.backspace()

    def handle_key(self, key):
        if self.target_input:
            if key == " ":
                self.target_input.insert(" ")
                return

            cleaned_key = key.strip()
            if self.is_shift_on and cleaned_key.isalpha():
                self.target_input.insert(cleaned_key.upper())
                self.toggle_shift()
            else:
                self.target_input.insert(cleaned_key)
