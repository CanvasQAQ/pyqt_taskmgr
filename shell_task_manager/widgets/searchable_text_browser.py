from PyQt5.QtWidgets import (QTextBrowser, QLineEdit, QPushButton, QHBoxLayout,
                             QVBoxLayout, QWidget, QApplication, QMainWindow)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QTextCursor, QTextCharFormat, QColor, QKeyEvent, QFont, QIcon
from ..utils import get_resource_path

class MaterialSearchBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_browser = parent
        self.setup_ui()
        self.hide()

        # Store original background format
        self.original_format = QTextCharFormat()
        self.original_background = None

    def setup_ui(self):
        self.setObjectName("MaterialSearchBar")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.SubWindow)
        # Material Design 3 style
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            MaterialSearchBar {
                background-color: rgba(255, 255, 255, 0.95);
                border: 1px solid #000000;
                border-radius: 8px;
                padding: 2px;
            }
            QLineEdit {
                background-color: transparent;
                border: none;
                color: #212121;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 14px;
                selection-background-color: #2196F3;
                selection-color: #FFFFFF;
            }
            QLineEdit:focus {
                 border: none;
            }
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 4px;
                padding: 4px;
                min-width: 24px;
                min-height: 24px;
            }
            QPushButton:hover {
                background-color: #F5F5F5;
            }
            QPushButton:pressed {
                background-color: #EEEEEE;
            }
            QPushButton:disabled {
                color: #1d1d1d;
            }
        """)

        # Layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        # Search input field
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search...")
        self.search_input.textChanged.connect(self.on_search_text_changed)
        self.search_input.returnPressed.connect(self.find_next)
        layout.addWidget(self.search_input)

        # Previous button
        self.prev_button = QPushButton("")
        self.prev_button.setIcon(QIcon(get_resource_path('assets/icons/up.svg')))
        self.prev_button.setFixedSize(32, 32)
        self.prev_button.clicked.connect(self.find_previous)
        self.prev_button.setEnabled(False)
        layout.addWidget(self.prev_button)

        # Next button
        self.next_button = QPushButton("")
        self.next_button.setIcon(QIcon(get_resource_path('assets/icons/down.svg')))
        self.next_button.setFixedSize(32, 32)
        self.next_button.clicked.connect(self.find_next)
        self.next_button.setEnabled(False)
        layout.addWidget(self.next_button)

        # Close button
        self.close_button = QPushButton("")
        self.close_button.setIcon(QIcon(get_resource_path('assets/icons/close.svg')))
        self.close_button.setFixedSize(32, 32)
        self.close_button.clicked.connect(self.hide_search)
        layout.addWidget(self.close_button)

        # Search related variables
        self.search_results = []
        self.current_index = -1
        self.highlight_format = QTextCharFormat()
        self.highlight_format.setBackground(QColor(255, 204, 0, 60))  # Orange highlight

    def on_search_text_changed(self, text):
        """Handle search text change"""
        if not text.strip():
            self.clear_highlights()
            self.prev_button.setEnabled(False)
            self.next_button.setEnabled(False)
            self.current_index = -1
        else:
            self.perform_search(text)

    def perform_search(self, keyword):
        """Execute search"""
        self.clear_highlights()
        self.search_results = []

        # Save original background color on first search
        if self.original_background is None:
            cursor = self.parent_browser.textCursor()
            cursor.movePosition(QTextCursor.Start)
            char_format = cursor.charFormat()
            self.original_background = char_format.background()
            self.original_format.setBackground(self.original_background)

        cursor = self.parent_browser.textCursor()
        cursor.movePosition(QTextCursor.Start)

        # Find all matches
        while True:
            cursor = self.parent_browser.document().find(keyword, cursor)
            if cursor.isNull():
                break

            # Record match position
            start_pos = cursor.selectionStart()
            end_pos = cursor.selectionEnd()
            self.search_results.append((start_pos, end_pos))

            # Highlight match
            cursor.mergeCharFormat(self.highlight_format)

        # Update button states
        has_results = len(self.search_results) > 0
        self.prev_button.setEnabled(has_results)
        self.next_button.setEnabled(has_results)

        if has_results:
            self.current_index = 0
            self.jump_to_result(self.current_index)

    def clear_highlights(self):
        """Clear all highlights"""
        if not self.search_results:
            return

        # Use saved original background color to restore
        clear_format = QTextCharFormat()
        if self.original_background:
            clear_format.setBackground(self.original_background)
        else:
            # If no saved background color, use default background (usually white)
            clear_format.setBackground(QColor(255, 255, 255))

        # Clear only search result areas
        document = self.parent_browser.document()
        cursor = QTextCursor(document)

        for start_pos, end_pos in self.search_results:
            cursor.setPosition(start_pos)
            cursor.setPosition(end_pos, QTextCursor.KeepAnchor)
            cursor.mergeCharFormat(clear_format)

        self.search_results = []
        self.current_index = -1

    def find_next(self):
        """Find next match"""
        if not self.search_results:
            return

        self.current_index = (self.current_index + 1) % len(self.search_results)
        self.jump_to_result(self.current_index)

    def find_previous(self):
        """Find previous match"""
        if not self.search_results:
            return

        self.current_index = (self.current_index - 1) % len(self.search_results)
        self.jump_to_result(self.current_index)

    def jump_to_result(self, index):
        """Jump to specific result"""
        if 0 <= index < len(self.search_results):
            start_pos, end_pos = self.search_results[index]
            cursor = self.parent_browser.textCursor()
            cursor.setPosition(start_pos)
            cursor.setPosition(end_pos, QTextCursor.KeepAnchor)
            self.parent_browser.setTextCursor(cursor)
            self.parent_browser.ensureCursorVisible()

    def clear_highlights_all(self):
        """Clear all highlights"""
        cursor = self.parent_browser.textCursor()
        cursor.select(QTextCursor.Document)

        normal_format = QTextCharFormat()
        normal_format.setBackground(Qt.transparent)
        cursor.mergeCharFormat(normal_format)

        cursor.clearSelection()
        self.parent_browser.setTextCursor(cursor)

    def hide_search(self):
        """Hide search box"""
        self.clear_highlights()
        self.search_input.clear()
        self.hide()

    def show_search(self):
        """Show search box"""
        self.show()
        self.search_input.setFocus()
        self.raise_()

class SearchableTextBrowser(QTextBrowser):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        # Material Design 3 style
        self.setStyleSheet("""
            QTextBrowser {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                padding: 5px;
            }
            QTextBrowser:focus {
                border: 2px solid #2196F3;
            }
        """)

        # Set font
        # font = QFont("Roboto", 11)
        # self.setFont(font)

        # Create search bar
        self.search_bar = MaterialSearchBar(self)
        self.search_bar.hide()

    def resizeEvent(self, event):
        """Handle resize event, keep search bar at top-right corner"""
        super().resizeEvent(event)
        if hasattr(self, 'search_bar'):
            # Position search bar at top-right corner
            search_width = 280
            search_height = 40
            x = self.width() - search_width - 16
            y = 16
            self.search_bar.setGeometry(x, y, search_width, search_height)

    def keyPressEvent(self, event: QKeyEvent):
        """Override key press event, support Ctrl+F to open search"""
        if event.modifiers() == Qt.ControlModifier and event.key() == Qt.Key_F:
            self.search_bar.show_search()
            event.accept()
        elif event.key() == Qt.Key_Escape and self.search_bar.isVisible():
            self.search_bar.hide_search()
            event.accept()
        else:
            super().keyPressEvent(event)

    def wheelEvent(self, event):
        """Hide search bar when scrolling"""
        if self.search_bar.isVisible():
            self.search_bar.hide()
        super().wheelEvent(event)