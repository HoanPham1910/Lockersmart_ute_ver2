from PyQt6.QtWidgets import QLineEdit
from PyQt6.QtCore import pyqtSignal

class CustomLineEdit(QLineEdit):
    focused = pyqtSignal(object)  # Phát tín hiệu khi được focus

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.focused.emit(self)  # Phát tín hiệu kèm theo chính nó