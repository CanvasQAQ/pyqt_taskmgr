from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt, QTimer

class FloatingInfoLabel(QLabel):
    """Floating information label for displaying temporary messages"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.hide_timer = QTimer()
        self.hide_timer.timeout.connect(self.hide)
        self.hide_timer.setSingleShot(True)

    def setup_ui(self):
        """Setup UI properties"""
        self.setStyleSheet("""
            background-color: rgba(255, 255, 255, 0);
            color: rgba(72, 119, 205, 1);
            border-radius: 10px;
            padding: 6px 12px;
            font-size: 12px;
            font-family: 'Microsoft YaHei', sans-serif;
        """)

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.SubWindow)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.hide()

    def show_message(self, message, duration=2000):
        """Show message with specified duration"""
        self.setText(message)
        self.adjustSize()

        if self.parent():
            parent_rect = self.parent().rect()
            x = parent_rect.width() - self.width() - 5
            y = parent_rect.height() - self.height() - 5
            x = max(5, x)
            y = max(5, y)
            self.move(x, y)

        self.show()
        self.raise_()
        self.hide_timer.start(duration)

    def format_time(self, seconds):
        """Format time for display"""
        if seconds < 0.001:
            return f"{seconds * 1000000:.0f}μs"
        elif seconds < 0.1:
            return f"{seconds * 1000:.1f}ms"
        else:
            return f"{seconds:.2f}s"