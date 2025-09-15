from PyQt5.QtWidgets import QPushButton, QMenu, QAction
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QIcon
from ..utils import get_resource_path
import os
import psutil
import gc

class MemoryMonitorThread(QThread):
    """Memory monitoring thread"""

    memory_updated = pyqtSignal(float, str, str)  # memory_size(MB), formatted_string, color_style

    def __init__(self):
        super().__init__()
        self.process = psutil.Process(os.getpid())

    def run(self):
        try:
            memory_info = self.process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            formatted_size, color = self.format_memory_with_color(memory_mb)
            self.memory_updated.emit(memory_mb, formatted_size, color)
        except Exception:
            self.memory_updated.emit(0, "N/A", "gray")

    def format_memory_with_color(self, memory_mb):
        """Format memory size and return color"""
        if memory_mb == 0:
            return "0 MB", "gray"

        if memory_mb < 1024:
            formatted = f"{memory_mb:.1f} MB"
        else:
            formatted = f"{memory_mb/1024:.1f} GB"

        if memory_mb > 1500:
            color = "red"
        elif memory_mb > 500:
            color = "orange"
        elif memory_mb > 300:
            color = "#ffa500"
        elif memory_mb > 100:
            color = "green"
        else:
            color = "green"

        return formatted, color

class MemoryMonitorWidget(QPushButton):
    """Memory monitor widget"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_widget()
        self.start_monitoring()

    def setup_widget(self):
        """Setup widget properties"""
        self.setFlat(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(100, 24)
        self.setStyleSheet("""
            MemoryMonitorWidget {
                background: rgba(240, 240, 240, 200);
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 2px 6px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 11px;
                font-weight: bold;
                text-align: center;
            }
            MemoryMonitorWidget:hover {
                background: rgba(220, 220, 220, 200);
                border: 1px solid #999999;
            }
        """)

        from ..utils import get_resource_path
        self.setIcon(QIcon(get_resource_path('assets/icons/memory.svg')))
        self.setText("Loading...")
        self.setToolTip("Application Memory Usage Monitor\nLeft Click: Refresh Memory Status\nRight Click: Memory Management Options")

    def start_monitoring(self):
        """Start monitoring"""
        self.refresh_memory()
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self.refresh_memory)
        self.monitor_timer.start(5000)

    def refresh_memory(self):
        """Refresh memory usage"""
        self.setText("Refreshing...")
        self.monitor_thread = MemoryMonitorThread()
        self.monitor_thread.memory_updated.connect(self.on_memory_updated)
        self.monitor_thread.start()

    def on_memory_updated(self, memory_mb, formatted_size, color):
        """Handle memory update"""
        self.setStyleSheet(f"""
            MemoryMonitorWidget {{
                background: rgba(240, 240, 240, 200);
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 2px 6px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 11px;
                font-weight: bold;
                text-align: center;
                color: {color};
            }}
        """)

        self.setText(formatted_size)

        tooltip_text = f"Memory Usage: {formatted_size}\n"
        if color == "red":
            tooltip_text += "⚠️ Warning: Memory usage exceeds 1500MB\n"
        elif color == "orange":
            tooltip_text += "⚠️ Notice: Memory usage exceeds 500MB\n"
        tooltip_text += "Left Click: Refresh Status\nRight Click: Memory Management"

        self.setToolTip(tooltip_text)

    def mousePressEvent(self, event):
        """Handle mouse press"""
        if event.button() == Qt.LeftButton:
            self.refresh_memory()
        elif event.button() == Qt.RightButton:
            self.show_memory_menu(event)
        super().mousePressEvent(event)

    def show_memory_menu(self, event):
        """Show memory management menu"""
        menu = QMenu(self)
        free_memory_action = QAction("Free Unused Memory", self)
        free_memory_action.setIcon(QIcon(get_resource_path('assets/icons/delete.svg')))
        free_memory_action.triggered.connect(self.free_unused_memory)
        menu.addAction(free_memory_action)

        gc_action = QAction("Force Garbage Collection", self)
        gc_action.setIcon(QIcon(get_resource_path('assets/icons/recycle.svg')))
        gc_action.triggered.connect(self.force_garbage_collection)
        menu.addAction(gc_action)

        menu.exec_(event.globalPos())

    def free_unused_memory(self):
        """Free unused memory"""
        gc.collect()
        self.refresh_memory()

    def force_garbage_collection(self):
        """Force garbage collection"""
        collected = gc.collect(0) + gc.collect(1)
        self.refresh_memory()

    def stop_monitoring(self):
        """Stop monitoring"""
        if hasattr(self, 'monitor_timer'):
            self.monitor_timer.stop()

    def set_refresh_interval(self, interval_ms):
        """Set refresh interval"""
        if hasattr(self, 'monitor_timer'):
            self.monitor_timer.stop()
            self.monitor_timer.start(interval_ms)