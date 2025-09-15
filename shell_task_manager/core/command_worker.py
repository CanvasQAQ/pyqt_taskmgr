from PyQt5.QtCore import QThread, pyqtSignal
import time
import os
import re
import signal
import fcntl
import termios
import struct
import pty

def set_pty_size(fd, rows, cols, xpixels=0, ypixels=0):
    """Set PTY window size"""
    winsize = struct.pack("HHHH", rows, cols, xpixels, ypixels)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, winsize)

class CommandWorker(QThread):
    """Command execution worker thread"""

    output_signal = pyqtSignal(str, str)
    finished_signal = pyqtSignal(str)
    task_event_signal = pyqtSignal(str, str, dict)
    input_required_signal = pyqtSignal(str, str)
    input_no_longer_needed = pyqtSignal(str)
    # Signal for requesting display cleanup
    cleanup_display_signal = pyqtSignal(str)

    def __init__(self, task_id, command, log_path=None):
        super().__init__()
        self.task_id = task_id
        self.command = command
        self.log_path = log_path
        self._running = True
        self.alias = None  # Optional display alias
        self.buffer = ""
        self._finished = False
        self._terminaled = False
        self.start_time = None
        self.end_time = None
        self.exit_code = None
        self.awaiting_input = False
        self.last_input_prompt = ""
        self.master_fd = None
        self.child_pid = None

    def run(self):
        self.start_time = time.time()
        self.task_event_signal.emit(self.task_id, "START", {
            "command": self.command,
            "start_time": self.start_time
        })

        self.master_fd, slave_fd = pty.openpty()
        set_pty_size(self.master_fd, 50, 90)
        self.child_pid = os.fork()

        if self.child_pid == 0:
            # Child process
            os.setsid()
            os.dup2(slave_fd, 0)
            os.dup2(slave_fd, 1)
            os.dup2(slave_fd, 2)
            os.close(self.master_fd)
            os.execvp("/bin/bash", ["/bin/bash", "-c", self.command])
        else:
            # Parent process
            os.close(slave_fd)
            while self._running:
                try:
                    data = os.read(self.master_fd, 1024).decode(errors='ignore')
                    if data:
                        self.buffer += data
                        self.detect_input_prompt(data)
                except OSError:
                    break

            try:
                pid, status = os.waitpid(self.child_pid, 0)
                self.exit_code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else -1
            except ChildProcessError:
                self.exit_code = -1

            os.close(self.master_fd)
            self.master_fd = None
            self.end_time = time.time()
            self._finished = True

            duration = self.end_time - self.start_time
            status = "TERMINATED" if self._terminaled else "COMPLETED"
            self.task_event_signal.emit(self.task_id, "END", {
                "duration": duration,
                "status": status,
                "exit_code": self.exit_code,
                "end_time": self.end_time
            })

    def send_input(self, input_text):
        """Send input to command"""
        if self.master_fd and self._running and self.awaiting_input:
            try:
                input_data = (input_text + "\n").encode()
                os.write(self.master_fd, input_data)
                self.awaiting_input = False
                return True
            except (OSError, BrokenPipeError):
                return False
        return False

    def detect_input_prompt(self, text):
        """Detect input prompts"""
        input_patterns = [
            r'password:', r'输入', r'input:', r'\[y/n\]', r'\(yes/no\)',
            r'continue\?', r'proceed\?', r'confirm', r'确认', r':\s*$'
        ]

        was_awaiting_input = self.awaiting_input

        for pattern in input_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                self.input_no_longer_needed.emit(self.task_id)
                self.awaiting_input = True
                self.last_input_prompt = text.strip()
                self.input_required_signal.emit(self.task_id, self.last_input_prompt)
                break
        else:
            if text.strip() and was_awaiting_input:
                self.awaiting_input = False
                self.input_no_longer_needed.emit(self.task_id)

    def flush(self):
        """Flush output buffer"""
        if self.buffer:
            self.output_signal.emit(self.task_id, self.buffer)
            self.buffer = ""
        if self._finished and not self.buffer:
            self._running = False
            self.finished_signal.emit(self.task_id)

    def stop(self):
        """Stop the worker"""
        self._running = False
        self._terminaled = True
        if self.child_pid and self.master_fd:
            try:
                os.kill(self.child_pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

    def clear_display(self):
        """Clear display and internal text without changing log files"""
        # Emit cleanup signal to request UI clearing
        self.cleanup_display_signal.emit(self.task_id)

        # Clear internal buffer
        self.buffer = ""

        # Reset input-related states
        self.awaiting_input = False
        self.last_input_prompt = ""

    def _status(self):
        if self._running:
            return "_running"
        elif self._finished:
            return "_finished"
        elif self._terminaled:
            return "_terminaled"
        return "unknown"