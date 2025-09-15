import sys
import logging
from PyQt5.QtCore import QObject, pyqtSignal


class SystemOutputRedirector(QObject):
    """System output redirector - captures all print and logging output to system monitor task"""

    # Signal definition
    output_captured = pyqtSignal(str)  # Captured output text

    def __init__(self, task_manager=None):
        super().__init__()
        self.task_manager = task_manager
        self.system_task_id = None
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        self.original_logging_handlers = []
        self.is_redirecting = False

    def set_system_task_id(self, task_id):
        """Set system monitor task ID"""
        self.system_task_id = task_id

    def start_redirection(self):
        """Start redirecting system output"""
        if self.is_redirecting:
            return

        # Save original logging handlers
        root_logger = logging.getLogger()
        self.original_logging_handlers = root_logger.handlers[:]

        # Replace system stdout/stderr
        sys.stdout = self
        sys.stderr = self

        # Configure logging redirect to current object
        root_logger.handlers.clear()
        handler = logging.StreamHandler(self)
        formatter = logging.Formatter('[%(levelname)s] %(name)s: %(message)s')
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)
        root_logger.setLevel(logging.INFO)

        self.is_redirecting = True

        # Send startup message
        self.write("=== System Output Redirection Started ===\n")

    def stop_redirection(self):
        """Stop redirecting system output"""
        if not self.is_redirecting:
            return

        # Send stop message
        self.write("=== System Output Redirection Stopped ===\n")

        # Restore original stdout/stderr
        sys.stdout = self.original_stdout
        sys.stderr = self.original_stderr

        # Restore original logging handlers
        root_logger = logging.getLogger()
        root_logger.handlers.clear()
        for handler in self.original_logging_handlers:
            root_logger.addHandler(handler)

        self.is_redirecting = False

    def write(self, text):
        """Intercept all output"""
        if not text.strip():  # Skip empty lines
            return

        # Send to task manager (if has system task ID)
        if self.system_task_id and self.task_manager:
            self.task_manager.handle_output(self.system_task_id, text)

        # Emit signal to subscribers
        self.output_captured.emit(text)

        # Comment out console output, completely redirect to GUI
        # self.original_stdout.write(text)

    def flush(self):
        """Flush buffer"""
        self.original_stdout.flush()

    def close(self):
        """Close redirector"""
        self.stop_redirection()


class SystemMonitorConfig:
    """System monitor configuration"""

    # System task configuration
    SYSTEM_TASK_ID = "system_monitor_001"
    SYSTEM_TASK_NAME = "[System Monitor]"
    SYSTEM_TASK_DESCRIPTION = "System monitor task - captures all application output"

    CAPTURE_PRINT = True        # Capture print output
    CAPTURE_LOGGING = True      # Capture logging output
    CAPTURE_STDERR = True       # Capture error output

    SHOW_TIMESTAMP = True       # Show timestamp
    SHOW_LOG_LEVEL = True       # Show log level

    FILTER_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    MAX_LINE_LENGTH = 1000      # Single line maximum length limit

    # System task alias (for display)
    SYSTEM_TASK_ALIAS = "System Monitor"


class OutputCleaner:
    """Output cleaner for system monitor tasks"""

    def __init__(self, system_monitor_id):
        self.system_monitor_id = system_monitor_id

    def request_cleanup(self, task_manager=None):
        """Request cleanup of system monitor task display"""
        if task_manager and self.system_monitor_id in task_manager.workers:
            worker = task_manager.workers[self.system_monitor_id]
            # Call worker's clear_display method
            if hasattr(worker, 'clear_display'):
                worker.clear_display()

    @staticmethod
    def is_system_monitor_task(task_id):
        """Check if task is system monitor task"""
        system_task_ids = [
            "system_monitor_001",
            "system_monitor",
            "System Monitor",
            SystemMonitorConfig.SYSTEM_TASK_ID
        ]
        return task_id in system_task_ids