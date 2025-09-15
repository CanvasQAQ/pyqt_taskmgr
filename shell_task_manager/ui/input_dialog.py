from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton,
                             QHBoxLayout, QTextBrowser, QMenu, QTextEdit, QWidget, QApplication)
from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtGui import QIcon
from ..utils import get_resource_path

class TaskInputDialog(QDialog):
    """Task input dialog for handling command input requirements"""

    input_submitted = pyqtSignal(str, str)  # task_id, input_text
    dialog_closed = pyqtSignal(str)  # task_id

    def __init__(self, task_id, prompt_text, parent=None):
        super().__init__(parent, Qt.Window | Qt.WindowStaysOnTopHint)
        self.task_id = task_id
        self.setWindowTitle(f"Input Required - Task {task_id}")
        self.resize(500, 450)
        self.setMinimumSize(400, 350)

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Task info and command info (compact layout)
        info_layout = QHBoxLayout()

        task_info = QLabel(f"<b>Task:</b> {task_id}")
        task_info.setFixedHeight(25)
        info_layout.addWidget(task_info)

        info_layout.addStretch()

        # Command info (if available) - compact display
        if parent and hasattr(parent, 'get_task_command'):
            command = parent.get_task_command(task_id)
            if command:
                # Show only first 30 chars of command to save space
                short_command = command[:30] + "..." if len(command) > 30 else command
                command_label = QLabel(f"<b>Command:</b> <code>{short_command}</code>")
                command_label.setFixedHeight(25)
                info_layout.addWidget(command_label)

        main_layout.addLayout(info_layout)

        # Prompt text (expanded area)
        prompt_content = QLabel(prompt_text)
        prompt_content.setWordWrap(True)
        prompt_content.setTextInteractionFlags(Qt.TextSelectableByMouse)
        prompt_content.setMinimumHeight(120)
        prompt_content.setStyleSheet("""
            QLabel {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 8px;
            }
        """)
        main_layout.addWidget(prompt_content)

        # Input field
        input_layout = QHBoxLayout()
        input_label = QLabel("Input:")
        input_layout.addWidget(input_label)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Please enter content...")
        input_layout.addWidget(self.input_field, 1)
        main_layout.addLayout(input_layout)

        # Quick preset buttons (minimal layout)
        preset_layout = QHBoxLayout()
        presets = ["Enter", "Y", "N", "Yes", "No"]

        for preset in presets:
            btn = QPushButton(preset)
            btn.setFixedSize(60, 30)
            btn.clicked.connect(lambda checked, text=preset: self.use_preset(text))
            preset_layout.addWidget(btn)

        preset_layout.addStretch()
        main_layout.addLayout(preset_layout)

        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.close)

        self.send_button = QPushButton("Send")
        self.send_button.setDefault(True)
        self.send_button.setObjectName("sendButton")
        self.send_button.clicked.connect(self.send_input)

        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.send_button)
        main_layout.addLayout(button_layout)

        self.input_field.returnPressed.connect(self.send_input)

        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
                font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
                font-size: 13px;
            }
            QLineEdit {
                padding: 6px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                font-size: 13px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #80bdff;
            }
            QPushButton {
                padding: 6px 12px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                font-size: 12px;
                background-color: #f8f9fa;
            }
            QPushButton:hover {
                background-color: #e9ecef;
            }
            QPushButton:pressed {
                background-color: #dee2e6;
            }
            #sendButton {
                background-color: #007bff;
                color: white;
                border: none;
            }
            #sendButton:hover {
                background-color: #0056b3;
            }
            #sendButton:pressed {
                background-color: #004085;
            }
            QTextEdit {
                border: 1px solid #ced4da;
                border-radius: 4px;
                padding: 6px;
                font-size: 12px;
                background-color: #f8f9fa;
                font-family: 'Courier New', monospace;
            }
        """)

        self.input_field.setFocus()
        self.center_on_screen()

    def center_on_screen(self):
        """Center dialog on screen"""
        screen_geometry = QApplication.desktop().screenGeometry()
        x = (screen_geometry.width() - self.width()) // 2
        y = (screen_geometry.height() - self.height()) // 2
        self.move(x, y)

    def use_preset(self, text):
        """Use preset input"""
        self.input_field.setText(text)
        self.send_input()

    def send_input(self):
        """Send input"""
        input_text = self.input_field.text().strip()
        if input_text:
            self.input_submitted.emit(self.task_id, input_text)
            self.accept()

    def closeEvent(self, event):
        """Handle close event"""
        self.dialog_closed.emit(self.task_id)
        super().closeEvent(event)

    def contextMenuEvent(self, event):
        """Handle context menu event"""
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px 6px 12px;
                font-size: 11px;
            }
            QMenu::item:selected {
                background-color: #007bff;
                color: white;
            }
        """)

        input_menu = menu.addMenu("Send Input")
        input_menu.setIcon(QIcon(get_resource_path('assets/icons/send.svg')))

        presets = ["Enter", "Y", "N", "Yes", "No", "Continue", "Cancel", "OK"]
        for preset in presets:
            action = input_menu.addAction(preset)
            action.triggered.connect(
                lambda checked, text=preset: self.use_preset(text)
            )

        menu.addSeparator()
        copy_action = menu.addAction("Copy Prompt Content")
        copy_action.setIcon(QIcon(get_resource_path('assets/icons/copy.svg')))
        copy_action.triggered.connect(lambda: QApplication.clipboard().setText(self.windowTitle()))

        menu.exec_(event.globalPos())

    def show_custom_input(self):
        """Show custom input"""
        self.input_field.setFocus()
        self.input_field.selectAll()