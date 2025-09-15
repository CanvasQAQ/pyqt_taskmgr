from PyQt5.QtWidgets import (QApplication, QTextBrowser, QLabel, QVBoxLayout, 
                             QWidget, QMainWindow, QPushButton)
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QFont
import sys

class FloatingInfoLabel(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.hide_timer = QTimer()
        self.hide_timer.timeout.connect(self.hide)
        self.hide_timer.setSingleShot(True)
        
    def setup_ui(self):
        # 设置样式
        self.setStyleSheet("""
            background-color: rgba(50, 50, 50, 220);
            color: white;
            border-radius: 8px;
            padding: 6px 12px;
            font-size: 11px;
            font-family: 'Microsoft YaHei', sans-serif;
        """)
        
        # 设置字体
        font = QFont()
        font.setPointSize(9)
        self.setFont(font)
        
        # 关键设置：不参与布局，浮动在上面
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.ToolTip)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        
        # 初始隐藏
        self.hide()
        
    def show_message(self, message, duration=2000):
        """显示消息并在指定时间后自动隐藏"""
        self.setText(message)
        self.adjustSize()
        
        if self.parent():
            # 计算在父组件内的相对位置
            parent_rect = self.parent().rect()
            x = parent_rect.width() - self.width() - 15
            y = parent_rect.height() - self.height() - 15
            
            # 确保位置在可见范围内
            x = max(5, x)
            y = max(5, y)
            
            self.move(x, y)
        
        self.show()
        self.raise_()  # 确保在最前面
        self.hide_timer.start(duration)
    
    def format_time(self, seconds):
        """格式化时间显示"""
        if seconds < 0.001:  # 小于1ms
            return f"{seconds * 1000000:.0f}μs"
        elif seconds < 0.1:   # 小于100ms
            return f"{seconds * 1000:.1f}ms"
        else:                # 大于等于100ms
            return f"{seconds:.2f}s"

class EnhancedTextBrowser(QTextBrowser):
    def __init__(self, parent=None):
        super().__init__(parent)
        # 创建悬浮标签，但不添加到布局中
        self.floating_label = FloatingInfoLabel(self)
        
    def show_render_info(self, render_time):
        """显示渲染信息"""
        line_count = self.document().lineCount()
        formatted_time = self.floating_label.format_time(render_time)
        message = f"渲染 {line_count} 行耗时 {formatted_time}"
        self.floating_label.show_message(message, 2000)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("悬浮信息演示")
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建布局
        layout = QVBoxLayout(central_widget)
        
        # 创建TextBrowser
        self.text_browser = EnhancedTextBrowser()
        self.text_browser.setPlainText(self.generate_sample_text())
        layout.addWidget(self.text_browser)
        
        # 创建测试按钮
        test_button = QPushButton("测试渲染信息")
        test_button.clicked.connect(self.test_render_info)
        layout.addWidget(test_button)
        
        # 创建其他控件，证明不会影响布局
        other_button = QPushButton("其他按钮")
        layout.addWidget(other_button)
        
        # 立即测试显示
        QTimer.singleShot(1000, self.test_render_info)
    
    def generate_sample_text(self):
        """生成示例文本"""
        lines = []
        for i in range(200):
            lines.append(f"这是第 {i+1} 行文本，用于测试悬浮信息显示功能。")
        return "\n".join(lines)
    
    def test_render_info(self):
        """测试显示渲染信息"""
        render_time = 0.02532792091369629  # 示例时间
        self.text_browser.show_render_info(render_time)

# 运行应用
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
