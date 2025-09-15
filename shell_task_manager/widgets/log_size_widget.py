from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QMenu, QAction, QPushButton
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon
from ..utils import get_resource_path
import os
import glob

class MiniSizeCalculatorThread(QThread):
    """Lightweight background thread for calculating folder size"""
    size_calculated = pyqtSignal(str, str)  # formatted_string, color_style
    
    def __init__(self, directory_path):
        super().__init__()
        self.directory_path = directory_path
    
    def run(self):
        total_size = 0
        if os.path.exists(self.directory_path):
            for dirpath, dirnames, filenames in os.walk(self.directory_path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total_size += os.path.getsize(filepath)
                    except OSError:
                        continue
        
        # Format size and determine color
        formatted_size, color = self.format_size_with_color(total_size)
        self.size_calculated.emit(formatted_size, color)
    
    def format_size_with_color(self, size_bytes):
        """Format file size and return color"""
        if size_bytes == 0:
            return "0 B", "green"
        
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        size = float(size_bytes)
        
        while size >= 1024 and i < len(size_names) - 1:
            size /= 1024
            i += 1
        
        formatted = f"{size:.1f}{size_names[i]}"
        
        # Color logic
        if size_bytes > 100 * 1024 * 1024:  # >100MB
            color = "red"
        elif size_bytes > 50 * 1024 * 1024:  # >50MB
            color = "orange"
        elif size_bytes > 10 * 1024 * 1024:  # >10MB
            color = "#ffa500"  # orange
        else:
            color = "green"
        
        return formatted, color

class MiniLogSizeWidget(QPushButton):
    """Lightweight log size monitor widget (using local SVG icon)"""
    
    def __init__(self, log_directory="logs", parent=None):
        super().__init__(parent)
        self.log_directory = log_directory
        self.setup_widget()
        self.start_monitoring()
    
    def setup_widget(self):
        """Setup widget basic properties"""
        self.setMaximumWidth(100)
        self.setMaximumHeight(30)
        self.setMinimumWidth(80)
        
        # Set style
        self.setStyleSheet("""
            MiniLogSizeWidget {
                background: rgba(240, 240, 240, 200);
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 2px 8px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 11px;
                font-weight: bold;
            }
        """)
        
        # Load local SVG icon
        from ..utils import get_resource_path
        self.setIcon(QIcon(get_resource_path('assets/icons/disk.svg')))
        self.setText("...")
        self.setToolTip("Log Folder Size Monitor\nLeft Click: Refresh\nRight Click: Manage")
    
        
    
    def start_monitoring(self):
        """Start monitoring"""
        self.refresh_size()
        
        # Periodic refresh (every 60 seconds)
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self.refresh_size)
        self.monitor_timer.start(60000)
    
    def refresh_size(self):
        """Refresh log size (non-blocking)"""
        
        # Start background thread to calculate size
        self.calculator_thread = MiniSizeCalculatorThread(self.log_directory)
        self.calculator_thread.size_calculated.connect(self.on_size_calculated)
        self.calculator_thread.start()
    
    def on_size_calculated(self, formatted_size, color):
        """Size calculation complete callback"""
        # Update display
        self.setStyleSheet(f"""
            MiniLogSizeWidget {{
                background: rgba(240, 240, 240, 200);
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 2px 8px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 11px;
                font-weight: bold;
                color: {color};
            }}
        """)

        self.setText(formatted_size)

        
        # Update tooltip information
        if color == "red":
            self.setToolTip(f"⚠️ Warning: Log size {formatted_size} (exceeds 100MB)\nLeft Click: Refresh\nRight Click: Manage")
        else:
            self.setToolTip(f"Log size: {formatted_size}\nLeft Click: Refresh\nRight Click: Manage")
    
    def set_log_directory(self, directory):
        """Set log directory"""
        self.log_directory = directory
        self.refresh_size()
    
    def stop_monitoring(self):
        """Stop monitoring"""
        if hasattr(self, 'monitor_timer'):
            self.monitor_timer.stop()
    
    def set_svg_icon(self, svg_path):
        """Set custom SVG icon"""
        if os.path.exists(svg_path):
            try:
                self.svg_path = svg_path
                self.refresh_size()
            except Exception as e:
                print(f"Cannot set SVG icon: {e}")

    def mousePressEvent(self, event):
        """Handle mouse click event: left click refreshes, right click shows log management menu"""
        if event.button() == Qt.LeftButton:
            self.refresh_size()
        elif event.button() == Qt.RightButton:
            self.show_log_menu(event)
        
        super().mousePressEvent(event)

    def show_log_menu(self, event):
        """Show log management right-click menu"""
        menu = QMenu(self)
        
        # Add refresh option
        refresh_action = QAction("Refresh Size", self)
        refresh_action.setIcon(QIcon(get_resource_path('assets/icons/refresh.svg')))
        refresh_action.triggered.connect(self.refresh_size)
        menu.addAction(refresh_action)
        
        menu.addSeparator()
        
        # Add clear log option
        clear_action = QAction("Clear Logs", self)
        clear_action.setIcon(QIcon(get_resource_path('assets/icons/delete.svg')))
        clear_action.triggered.connect(self.clear_log_files)
        menu.addAction(clear_action)
        
        menu.addSeparator()
        
        # Add open log directory option
        open_action = QAction("Open Directory", self)
        open_action.setIcon(QIcon(get_resource_path('assets/icons/folder.svg')))
        open_action.triggered.connect(self.open_log_directory)
        menu.addAction(open_action)
        
        # Show menu at mouse position
        menu.exec_(event.globalPos())

    def clear_log_files(self):
        """Delete all files in log directory that have permission to be deleted"""
        try:
            if not hasattr(self, 'log_directory') or not self.log_directory:
                return
            
            if not os.path.exists(self.log_directory):
                return
            
            # Get all log files
            log_files = []
            for pattern in ['*.log', '*.txt', '*.json']:
                log_files.extend(glob.glob(os.path.join(self.log_directory, pattern)))
            
            if not log_files:
                return
            
            # Delete files with permission
            deleted_count = 0
            failed_count = 0
            
            for log_file in log_files:
                try:
                    os.remove(log_file)
                    deleted_count += 1
                except (OSError, PermissionError):
                    failed_count += 1
                    continue
            
            # Refresh display
            self.refresh_size()
            
        except Exception:
            # Ignore all errors
            pass

    def open_log_directory(self):
        """Open log directory"""
        try:
            if os.path.exists(self.log_directory):
                import subprocess
                import platform
                
                system = platform.system()
                if system == "Windows":
                    os.startfile(self.log_directory)
                elif system == "Darwin":  # macOS
                    subprocess.Popen(["open", self.log_directory])
                else:  # Linux
                    subprocess.Popen(["xdg-open", self.log_directory])
        except Exception:
            pass

# 使用示例
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout
    
    class TestWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("Log Size Monitor Test")
            self.setGeometry(100, 100, 400, 200)
            
            central_widget = QWidget()
            self.setCentralWidget(central_widget)
            
            layout = QVBoxLayout(central_widget)
            
            # Create log size monitor widget
            self.log_monitor = MiniLogSizeWidget("./test_log")
            layout.addWidget(self.log_monitor)
            
            # Create test log directory
            os.makedirs("./test_log", exist_ok=True)
            
    app = QApplication(sys.argv)
    window = TestWindow()
    window.show()
    sys.exit(app.exec_())
