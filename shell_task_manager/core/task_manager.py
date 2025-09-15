from PyQt5.QtCore import QObject, pyqtSignal, QTimer
import time
import os
from ..utils import SystemMonitorConfig

class TaskManager(QObject):
    """Task management core - business logic layer"""

    # Signal definitions
    task_added = pyqtSignal(str, object)  # task_id, thread_obj
    task_removed = pyqtSignal(str)        # task_id
    task_selected = pyqtSignal(str)       # task_id
    task_status_changed = pyqtSignal(str) # task_id
    task_output_realtime = pyqtSignal(str, str)  # task_id, output_text
    task_event_signal = pyqtSignal(str, str, dict)
    input_required_signal = pyqtSignal(str, str)  # task_id, prompt_text
    input_no_longer_needed = pyqtSignal(str)  # task_id

    def __init__(self, log_directory):
        super().__init__()
        self.workers = {}
        self.task_outputs = {}
        self.current_selected_key = None
        self.timer = QTimer()
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.flush_all)
        self.timer.start()

        # Logging attributes
        self.log_directory = log_directory
        self.session_log_file = None
        self.setup_logging()

    def setup_logging(self):
        """Setup logging directory and files"""
        os.makedirs(self.log_directory, exist_ok=True)

        session_id = time.strftime("%Y%m%d_%H%M%S")
        self.session_log_file = os.path.join(self.log_directory, f"session_{session_id}.log")

        with open(self.session_log_file, 'a', encoding='utf-8') as f:
            f.write(f"=== Session Started: {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n\n")

    def add_task(self, command, alias=None):
        """Add new task
        Args:
            command: Shell command to execute
            alias: Optional display alias for the task
        """
        task_id = f"{int(time.time()*1000)}"
        task_log_file = os.path.join(self.log_directory, f"task_{task_id}.log")

        from .command_worker import CommandWorker
        worker = CommandWorker(task_id, command, task_log_file)

        # Store alias information if provided
        if alias:
            worker.alias = alias

        # Connect signals
        worker.output_signal.connect(self.handle_output)
        worker.finished_signal.connect(self.mark_task_finished)
        worker.task_event_signal.connect(self.handle_task_event)
        worker.input_required_signal.connect(self.input_required_signal)
        worker.input_no_longer_needed.connect(self.input_no_longer_needed)

        self.workers[task_id] = worker
        self.task_outputs[task_id] = []

        # Create task log file
        with open(task_log_file, 'w', encoding='utf-8') as f:
            f.write(f"=== Task Execution Log ===\n")
            f.write(f"Task ID: {task_id}\n")
            f.write(f"Command: {command}\n\n")
            f.write("=== Command Output ===\n")

        self.task_added.emit(task_id, worker)
        worker.start()
        return task_id

    def handle_task_event(self, task_id, event_type, event_data):
        """Handle task events"""
        timestamp = time.strftime("%H:%M:%S")

        if event_type == "START":
            session_entry = f"[{timestamp}] START: ID={task_id}, CMD=\"{event_data['command']}\"\n"
            with open(self.session_log_file, 'a', encoding='utf-8') as f:
                f.write(session_entry)
                f.flush()
                os.fsync(f.fileno())

            task_log_file = os.path.join(self.log_directory, f"task_{task_id}.log")
            start_time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(event_data['start_time']))
            with open(task_log_file, 'r+', encoding='utf-8') as f:
                content = f.read()
                f.seek(0)
                f.write(content.replace("=== Task Execution Log ===",
                                       f"=== Task Execution Log ===\nStart Time: {start_time_str}"))
                f.flush()
                os.fsync(f.fileno())

        elif event_type == "END":
            duration = event_data['duration']
            status = event_data['status']
            exit_code = event_data['exit_code']
            session_entry = f"[{timestamp}] END: ID={task_id}, DURATION={duration:.2f}s, STATUS={status}, EXIT={exit_code}\n"
            with open(self.session_log_file, 'a', encoding='utf-8') as f:
                f.write(session_entry)
                f.flush()
                os.fsync(f.fileno())

            task_log_file = os.path.join(self.log_directory, f"task_{task_id}.log")
            end_time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(event_data['end_time']))
            with open(task_log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n\n=== Execution Summary ===\n")
                f.write(f"End Time: {end_time_str}\n")
                f.write(f"Duration: {duration:.2f} seconds\n")
                f.write(f"Status: {status}\n")
                f.write(f"Exit Code: {exit_code}\n")
                f.flush()
                os.fsync(f.fileno())

        self.task_event_signal.emit(task_id, event_type, event_data)

    def handle_output(self, task_id, text):
        """Handle task output"""
        if task_id not in self.task_outputs:
            return

        # Output processing logic
        start = 0
        for i, c in enumerate(text):
            if c == '\n':
                self.task_outputs[task_id].append(text[start:i+1])
                start = i + 1
        if start < len(text):
            self.task_outputs[task_id].append(text[start:])

        self.task_output_realtime.emit(task_id, text)

        # Write to task log file
        task_log_file = os.path.join(self.log_directory, f"task_{task_id}.log")
        with open(task_log_file, 'a', encoding='utf-8') as f:
            f.write(text)
            f.flush()

    def send_input_to_task(self, task_id, input_text):
        """Send input to specified task"""
        if task_id in self.workers:
            worker = self.workers[task_id]
            success = worker.send_input(input_text)
            if success:
                worker.awaiting_input = False
            return success
        return False

    def delete_task(self, task_id):
        """Delete task"""
        if task_id not in self.workers:
            return False

        # 检查是否为系统任务（不可删除）
        if self.is_system_task(task_id):
            return False

        current_task_id = self.get_selected_task()
        thread = self.workers[task_id]

        if getattr(thread, "_running", False):
            return False

        if hasattr(thread, 'terminate'):
            thread.terminate()
            thread.wait()

        del self.workers[task_id]
        del self.task_outputs[task_id]

        if self.current_selected_key == task_id:
            self.current_selected_key = None
            self.task_selected.emit(None)

        self.task_removed.emit(task_id)
        return True

    def terminate_task(self, task_id):
        """Terminate task"""
        if task_id in self.workers:
            self.workers[task_id].stop()
            self.workers[task_id].terminate()
            self.workers[task_id].wait()
            self.task_status_changed.emit(task_id)
            return True
        return False

    def refresh_task_status(self, task_id):
        self.task_status_changed.emit(task_id)

    def set_selected_task(self, task_id):
        """Set current selected task"""
        if task_id in self.workers or task_id is None:
            self.current_selected_key = task_id
            self.task_selected.emit(task_id)
            return True
        return False

    def get_selected_task(self):
        """Get current selected task"""
        if self.current_selected_key:
            return self.workers.get(self.current_selected_key)
        return None

    def get_selected_task_output(self):
        """Get current selected task output"""
        if self.current_selected_key:
            return self.task_outputs.get(self.current_selected_key, [])
        return []

    def clear_finished_tasks(self):
        """Clear finished tasks"""
        finished_keys = [
            key for key, thread in self.workers.items()
            if not getattr(thread, "_running", False) and not self.is_system_task(key)
        ]

        for key in finished_keys:
            self.delete_task(key)

        return len(finished_keys)

    def flush_all(self):
        """Flush all task outputs"""
        for worker in list(self.workers.values()):
            if worker._status() not in ['_finished','_terminaled']:
                worker.flush()

    def mark_task_finished(self, task_id):
        """Mark task as finished"""
        if task_id in self.workers:
            self.task_status_changed.emit(task_id)

    def get_all_tasks(self):
        """Get all tasks"""
        return self.workers.copy()

    def get_task_output(self, task_id):
        """Get specified task output"""
        return self.task_outputs.get(task_id, [])

    def create_system_monitor_task(self):
        """创建系统监控任务（不可删除）"""
        system_task_id = SystemMonitorConfig.SYSTEM_TASK_ID

        if system_task_id in self.workers:
            return system_task_id  # 任务已存在

        # 创建特殊的系统任务worker
        from .command_worker import CommandWorker
        system_worker = CommandWorker(
            task_id=system_task_id,
            command=SystemMonitorConfig.SYSTEM_TASK_NAME,
            log_path=os.path.join(self.log_directory, f"task_{system_task_id}.log")
        )

        # 标记为系统任务（不可删除）
        system_worker.is_system_task = True
        system_worker._running = True  # 一直保持运行状态

        # 连接信号（但不启动线程，因为不需要PTY执行）
        system_worker.output_signal.connect(self.handle_output)
        system_worker.finished_signal.connect(self.mark_task_finished)
        system_worker.task_event_signal.connect(self.handle_task_event)

        # 存储任务
        self.workers[system_task_id] = system_worker
        self.task_outputs[system_task_id] = []

        # 创建任务日志文件
        with open(system_worker.log_path, 'w', encoding='utf-8') as f:
            f.write(f"=== System Monitor Task Log ===\n")
            f.write(f"Task ID: {system_task_id}\n")
            f.write(f"Description: {SystemMonitorConfig.SYSTEM_TASK_DESCRIPTION}\n")
            f.write(f"Created: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("=== System Output ===\n")

        # 发送任务添加事件
        self.task_added.emit(system_task_id, system_worker)

        # 记录到会话日志
        timestamp = time.strftime("%H:%M:%S")
        session_entry = f"[{timestamp}] SYSTEM_MONITOR_CREATED: ID={system_task_id}\n"
        with open(self.session_log_file, 'a', encoding='utf-8') as f:
            f.write(session_entry)
            f.flush()
            os.fsync(f.fileno())

        return system_task_id

    def is_system_task(self, task_id):
        """检查是否为系统任务"""
        if task_id in self.workers:
            worker = self.workers[task_id]
            return getattr(worker, 'is_system_task', False)
        return False

    def cleanup(self):
        """Cleanup all resources"""
        self.timer.stop()
        for worker in self.workers.values():
            if worker._running:
                worker.stop()
                worker.terminate()
                worker.wait()
    def clear_system_monitor_display(self):
        """Clear system monitor task display and internal text"""
        if hasattr(self, "system_monitor_id") and self.system_monitor_id:
            worker = self.workers.get(self.system_monitor_id)
            if worker and hasattr(worker, "clear_display"):
                worker.clear_display()


