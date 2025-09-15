#!/usr/bin/env python3
"""
Refactored Main Application Entry Point - Demonstrating Component Separation
"""

import sys
import time
import logging
import threading
import traceback
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QListWidget, QLabel, QSplitter, QCheckBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon
from shell_task_manager import ShellTaskManager
from shell_task_manager.widgets.memory_monitor import MemoryMonitorWidget
from shell_task_manager.widgets.log_size_widget import MiniLogSizeWidget


def restore_console_output():
    """Restore console output functionality"""
    try:
        # Try to re-enable standard output
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__

        # Reconfigure basic logging
        root_logger = logging.getLogger()
        root_logger.handlers.clear()
        handler = logging.StreamHandler(sys.__stderr__)
        formatter = logging.Formatter('[%(levelname)s] %(name)s: %(message)s')
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)
        root_logger.setLevel(logging.INFO)

    except Exception:
        # If recovery fails, at least ensure we can print error messages
        pass


def handle_emergency_error(error):
    """Handle emergency error situation"""
    # Restore console output
    restore_console_output()

    # Print prominent error title
    print("\n" + "="*80)
    print("🔥 Shell Task Manager Crash Report 🔥")
    print("="*80)
    print()

    # Print error type and message
    print(f"❌ Error Type: {type(error).__name__}")
    print(f"💬 Error Message: {str(error)}")
    print()

    # Print complete stack trace
    print("📋 Complete Stack Trace:")
    print("-"*80)
    traceback.print_exc()
    print("-"*80)
    print()

    # Print recovery suggestions
    print("🔧 Recommended Actions:")
    print("   1. Check specific issues in error information above")
    print("   2. If dependency issue, run: uv sync")
    print("   3. If permission issue, check file access permissions")
    print("   4. Restart application to resolve temporary issues")
    print("   5. If problem persists, report this error information")
    print()
    print("="*80)


def setup_emergency_error_handling():
    """Setup emergency error handling"""

    def emergency_exception_hook(exc_type, exc_value, exc_traceback):
        """Global uncaught exception handling hook"""
        restore_console_output()

        print("\n" + "="*80)
        print("🚨 Unhandled Exception Captured 🚨")
        print("="*80)
        print()

        print(f"❌ Exception Type: {exc_type.__name__}")
        print(f"💬 Exception Message: {str(exc_value)}")
        print()

        print("📋 Stack Trace:")
        print("-"*80)
        traceback.print_exception(exc_type, exc_value, exc_traceback)
        print("-"*80)
        print()

        print("="*80)

        # Ensure program exits
        sys.exit(1)

    # Set global exception hook
    sys.excepthook = emergency_exception_hook


class RefactoredShellTaskApp(QWidget):
    """Refactored Shell Task Manager Application with Separated Components"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Shell Task Manager - Refactored")
        # Set application window icon
        from shell_task_manager.utils import get_resource_path
        # self.setWindowIcon(QIcon(get_resource_path('assets/icons/app.svg')))
        self.resize(1200, 700)

        # Create the core task manager widget
        self.task_manager_widget = ShellTaskManager()

        self.init_ui()
        self.setup_command_inputs()
        self.setup_bottom_controls()
        self.setup_prefill_buttons()

        # Setup system monitor after UI is ready
        QTimer.singleShot(1000, self.setup_system_monitor)

    def init_ui(self):
        """Initialize main UI layout"""
        layout = QVBoxLayout(self)

        # Add prefill buttons area (will be populated later)
        self.prefill_layout = QHBoxLayout()
        layout.addLayout(self.prefill_layout)

        # Add command input area (will be populated later)
        self.command_layout = QHBoxLayout()
        layout.addLayout(self.command_layout)

        # Main splitter for task manager content
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self.task_manager_widget)
        splitter.setSizes([1200])
        layout.addWidget(splitter)

        # Add bottom controls area (will be populated later)
        self.bottom_layout = QHBoxLayout()
        layout.addLayout(self.bottom_layout)

    def setup_command_inputs(self):
        """Setup command input components"""
        # Command label
        self.command_label = QLabel("Command:")
        self.command_layout.addWidget(self.command_label)

        # Command input field
        self.command_input = QLineEdit()
        self.command_input.setClearButtonEnabled(True)
        self.command_input.setPlaceholderText("Enter shell command...")
        self.command_layout.addWidget(self.command_input, 1)

        # Run button
        self.run_button = QPushButton("Run")
        self.run_button.setToolTip("Execute the entered command")
        self.run_button.clicked.connect(self.execute_command)
        self.command_layout.addWidget(self.run_button)

    def setup_prefill_buttons(self):
        """Setup prefill command buttons"""
        self.prefill_commands = {
            "rich_m": ("python3 -m rich", "Rich Demo"),
            "input": ("python3 ~/pyqt_taskmgr/demo/input_test.py", "Input Test"),
            "ls": ("ls -la", "List Files"),
            "ps": ("ps aux", "Process List")
        }

        for name, (command, tooltip) in self.prefill_commands.items():
            button = QPushButton(name)
            button.setToolTip(f"Execute: {command}")

            button.clicked.connect(lambda checked, cmd=command, alias=tooltip: self.execute_prefill_command(cmd, alias))
            self.prefill_layout.addWidget(button)

        # Add stretch to push buttons to the left
        self.prefill_layout.addStretch()

    def setup_bottom_controls(self):
        """Setup bottom control components"""
        # Log size monitor
        self.log_size_widget = MiniLogSizeWidget("./test_log")
        self.bottom_layout.addWidget(self.log_size_widget)

        # Memory monitor
        self.memory_monitor = MemoryMonitorWidget()
        self.bottom_layout.addWidget(self.memory_monitor)

        # Clear button
        self.clear_button = QPushButton("Clear")
        self.clear_button.setFixedWidth(80)
        self.clear_button.setToolTip("Clear finished tasks")
        self.clear_button.clicked.connect(self.task_manager_widget.task_list.clear_finished_tasks)
        self.bottom_layout.addWidget(self.clear_button)

        # System Monitor clear button
        self.system_monitor_clear_button = QPushButton("Clear Monitor")
        self.system_monitor_clear_button.setFixedWidth(120)
        self.system_monitor_clear_button.setToolTip("Clear System Monitor display and internal text")
        self.system_monitor_clear_button.clicked.connect(self.clear_system_monitor_display)
        self.bottom_layout.addWidget(self.system_monitor_clear_button)

        # Auto scroll checkbox
        self.auto_scroll_checkbox = QCheckBox("Auto Scroll")
        self.auto_scroll_checkbox.setChecked(True)
        self.auto_scroll_checkbox.setToolTip("Automatically scroll to bottom when new output is added")

        # Connect auto scroll to task manager
        self.auto_scroll_checkbox.stateChanged.connect(
            lambda state: setattr(self.task_manager_widget, 'auto_scroll_enabled', state == Qt.Checked)
        )
        self.bottom_layout.addWidget(self.auto_scroll_checkbox)

        # Add stretch to push controls to the left
        self.bottom_layout.addStretch()

    def setup_system_monitor(self):
        """Setup system monitoring and select it"""
        if hasattr(self.task_manager_widget, 'set_system_monitor_as_selected'):
            self.task_manager_widget.set_system_monitor_as_selected()

    def execute_command(self):
        """Execute command from input field"""
        command = self.command_input.text().strip()
        if command:
            # You can specify an alias here if needed
            task_id = self.task_manager_widget.execute_command(command)
            if task_id:
                # Use logging instead of print to avoid UI output issues
                logging.info(f"Command executed with task ID: {task_id}")

    def execute_prefill_command(self, command, alias):
        """Execute prefill command with alias"""
        task_id = self.task_manager_widget.execute_command(command, alias=alias)
        if task_id:
            # Use logging instead of print to avoid UI output issues
            logging.info(f"Prefill command executed with task ID: {task_id}, alias: {alias}")

    def set_auto_scroll(self, enabled):
        """Set auto scroll state"""
        if hasattr(self.task_manager_widget, 'auto_scroll_checkbox'):
            self.task_manager_widget.auto_scroll_checkbox.setChecked(enabled)

    def clear_system_monitor_display(self):
        """Clear System Monitor display and internal text"""
        if hasattr(self.task_manager_widget, 'clear_system_monitor_display'):
            self.task_manager_widget.clear_system_monitor_display()


def main():
    """Main application entry point"""
    try:
        # Setup emergency error handling
        setup_emergency_error_handling()

        app = QApplication(sys.argv)
        window = RefactoredShellTaskApp()
        window.show()

        # Wait for UI to fully initialize before starting any tests
        sys.exit(app.exec_())

    except KeyboardInterrupt:
        # Handle user pressing Ctrl+C
        restore_console_output()
        print("\n👋 User interrupted program execution")
        sys.exit(0)

    except Exception as e:
        # Catch all other exceptions
        handle_emergency_error(e)
        sys.exit(1)


if __name__ == "__main__":
    main()