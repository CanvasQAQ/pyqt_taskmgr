import sys
import os
import time
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QListWidget, QListWidgetItem, QTextEdit, QCheckBox, QLabel, QSplitter
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QTextCursor

from .core.task_manager import TaskManager
from .ui.task_list import TaskList
from .ui.input_dialog import TaskInputDialog
from .widgets.searchable_text_browser import SearchableTextBrowser
from .widgets.memory_monitor import MemoryMonitorWidget
from .widgets.log_size_widget import MiniLogSizeWidget
from .widgets.floating_info_label import FloatingInfoLabel
from .utils.ansi_utils import parse_ansi, parse_ansi_only
from .utils import SystemOutputRedirector, SystemMonitorConfig

class ShellTaskManager(QWidget):
    """Main Shell Task Manager application window"""

    def __init__(self, log_directory="./test_log"):
        super().__init__()
        self.setWindowTitle("Shell Task Manager")
        # Set application window icon
        from .utils import get_resource_path
        self.resize(1000, 600)

        # Create task manager instance
        self.task_manager = TaskManager(log_directory)

        self.current_task_id = None
        self.input_dialogs = {}

        self.init_ui()
        self.load_material_style()

        # Connect task manager signals
        self.task_manager.task_added.connect(self.on_task_added)
        self.task_manager.task_selected.connect(self.on_task_selected)
        self.task_manager.task_output_realtime.connect(self.handle_realtime_output)
        self.task_manager.input_required_signal.connect(self.show_input_dialog)
        self.task_manager.input_no_longer_needed.connect(self.close_input_dialog)

        # Connect system output redirector signal (will be set in setup_system_monitor)
        # self.system_redirector.output_captured.connect(self.on_system_output_captured)

        # Setup system monitor (after UI is initialized)
        self.setup_system_monitor()

    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout(self)

        # Splitter for task list and output
        splitter = QSplitter(Qt.Horizontal)

        # Task list
        self.task_list = TaskList(self.task_manager)
        self.task_list.task_selection_changed.connect(self.on_task_selection_changed)

        # Output browser
        self.output_browser = SearchableTextBrowser()
        self.output_browser.setOpenExternalLinks(True)
        self.output_browser.setReadOnly(True)
        self.output_browser.setFont(QFont("Courier New", 10))
        self.floating_label = FloatingInfoLabel(self.output_browser)

        splitter.addWidget(self.task_list)
        splitter.addWidget(self.output_browser)
        splitter.setSizes([200, 800])
        layout.addWidget(splitter)

        # Bottom controls will be added by main application

    def on_task_added(self, task_id, worker_obj):
        """Handle task added event"""
        # 任务添加事件由TaskList自动处理，这里可以添加额外逻辑
        pass

    def setup_task_manager_connections(self):
        """Setup task manager signal connections"""
        self.task_manager.input_required_signal.connect(self.on_input_required)
        self.task_manager.input_no_longer_needed.connect(self.on_input_no_longer_needed)

    def on_input_required(self, task_id, prompt_text):
        """Handle input requirement"""
        self.close_all_input_dialogs()
        self.show_input_dialog(task_id, prompt_text)

    def on_input_no_longer_needed(self, task_id):
        """Handle input no longer needed"""
        self.close_input_dialog(task_id)

    def close_all_input_dialogs(self):
        """Close all input dialogs"""
        for task_id in list(self.input_dialogs.keys()):
            self.force_close_input_dialog(task_id)

    def show_input_dialog(self, task_id, prompt_text):
        """Show input dialog"""
        dialog = TaskInputDialog(task_id, prompt_text, self)
        dialog.input_submitted.connect(self.on_input_submitted)
        dialog.finished.connect(lambda result: self.on_input_dialog_closed(task_id))

        self.input_dialogs[task_id] = dialog
        dialog.show()
        dialog.activateWindow()

    def force_close_input_dialog(self, task_id):
        """Force close input dialog"""
        if task_id in self.input_dialogs:
            dialog = self.input_dialogs[task_id]
            try:
                dialog.input_submitted.disconnect()
                dialog.finished.disconnect()
                dialog.close()
                dialog.deleteLater()
                del self.input_dialogs[task_id]
            except Exception:
                pass

    def close_input_dialog(self, task_id):
        """Close input dialog"""
        if task_id in self.input_dialogs:
            dialog = self.input_dialogs[task_id]
            dialog.close()

    def on_input_dialog_closed(self, task_id):
        """Handle input dialog closed"""
        if task_id in self.input_dialogs:
            del self.input_dialogs[task_id]
        if hasattr(self, 'task_manager'):
            self.task_manager.input_no_longer_needed.emit(task_id)

    def on_input_submitted(self, task_id, input_text):
        """Handle input submission"""
        if hasattr(self, 'task_manager'):
            self.task_manager.send_input_to_task(task_id, input_text)
        self.close_input_dialog(task_id)

    def load_material_style(self):
        """Load material design style"""
        try:
            from .utils import get_resource_path
            with open(get_resource_path('assets/styles/material_scrollbar.qss'), 'r', encoding='utf-8') as f:
                style = f.read()
                QApplication.instance().setStyleSheet(style)
        except FileNotFoundError:
            pass

    def execute_command(self, command: str, alias: str = None) -> str:
        """Execute command and return task ID
        Args:
            command: Shell command to execute
            alias: Optional alias for display in task list
        Returns:
            str: Task ID
        """
        command = command.strip()
        self.output_browser.clear()
        if not command:
            return None

        task_id = self.task_manager.add_task(command, alias=alias)
        self.current_task_id = task_id
        self.select_task_in_list(task_id)
        return task_id

    
    def select_task_in_list(self, task_id):
        """Select task in list"""
        self.task_list.select_task(task_id)

    def handle_realtime_output(self, task_id, text):
        """Handle realtime output"""
        if self.current_task_id == task_id:
            auto_scroll_enabled = getattr(self, 'auto_scroll_enabled', True)
            parse_ansi(self.output_browser, text, auto_scroll_enabled)
            if auto_scroll_enabled:
                self.output_browser.moveCursor(QTextCursor.End)

    def get_task_command(self, task_id):
        """Get task command"""
        worker = self.task_manager.workers.get(task_id)
        if worker and hasattr(worker, 'command'):
            return worker.command
        return None

    def on_task_selected(self, task_id):
        """Handle task selected"""
        self.current_task_id = task_id
        if task_id:
            self.display_task_output(task_id)

    def on_task_selection_changed(self, task_id):
        """Handle task selection changed"""
        self.current_task_id = task_id
        if task_id:
            self.display_task_output(task_id)
        else:
            self.output_browser.clear()

    def display_task_output(self, task_id):
        """Display task output"""
        start_time = time.time()
        self.output_browser.clear()
        self.output_browser.setUpdatesEnabled(False)

        html_all = ""
        for line in self.task_manager.get_task_output(task_id):
            html_all += parse_ansi_only(line)

        self.output_browser.setHtml(html_all)
        self.output_browser.setUpdatesEnabled(True)

        # Check if auto scroll is enabled (default to True if not set by external component)
        auto_scroll_enabled = getattr(self, 'auto_scroll_enabled', True)
        if auto_scroll_enabled:
            self.output_browser.moveCursor(QTextCursor.End)

        end_time = time.time()
        line_count = len(self.task_manager.get_task_output(task_id))
        render_time = end_time - start_time
        self.on_rendering_complete(line_count, render_time)

    def on_rendering_complete(self, line_count, render_time):
        """Handle rendering complete"""
        formatted_time = self.floating_label.format_time(render_time)
        message = f"Loaded {line_count} lines in {formatted_time}"
        self.floating_label.show_message(message, 2000)

    def setup_system_monitor(self):
        """Setup system output redirection"""
        # Create system output redirector
        self.system_redirector = SystemOutputRedirector(self.task_manager)

        # Connect system output signals
        self.system_redirector.output_captured.connect(self.on_system_output_captured)

        # Create system monitor task
        self.system_task_id = self.task_manager.create_system_monitor_task()
        self.system_redirector.set_system_task_id(self.system_task_id)

        # Start redirection
        self.system_redirector.start_redirection()

        # Auto select system task
        QTimer.singleShot(1000, lambda: self.select_task_in_list(self.system_task_id))

    def on_system_output_captured(self, text):
        """Handle system output capture - this should be handled by task_manager.handle_output"""
        # System output is already handled by task_manager.handle_output, additional logic can be added here
        pass

    def terminate_task(self):
        """Terminate current task"""
        if self.current_task_id:
            self.task_manager.terminate_task(self.current_task_id)

    def closeEvent(self, event):
        """Handle close event"""
        # Stop system output redirection
        if hasattr(self, 'system_redirector'):
            self.system_redirector.stop_redirection()
        self.task_manager.cleanup()
        event.accept()

    def set_system_monitor_as_selected(self):
        """Set system monitor as the selected task"""
        if hasattr(self, 'system_task_id'):
            self.current_task_id = self.system_task_id
            self.select_task_in_list(self.system_task_id)


    def clear_system_monitor_display(self):
        """Clear system monitor task display and internal text"""
        if hasattr(self, 'system_task_id') and self.system_task_id:
            # Use OutputCleaner to clean up display
            from .utils.system_output_redirector import OutputCleaner
            cleaner = OutputCleaner(self.system_task_id)
            cleaner.request_cleanup(self.task_manager)


