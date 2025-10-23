import sys
import time
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                           QHBoxLayout, QListWidget, QLabel, QPushButton, 
                           QMenu, QAction, QSplitter, QFrame, QListWidgetItem,
                           QStyledItemDelegate, QStyle, QStyleOptionViewItem,
                           QShortcut, QMessageBox)
from PyQt5.QtCore import Qt, QSize, QPoint, QRect, QFile, QTextStream
from PyQt5.QtGui import QPainter, QColor, QBrush, QPen, QFont, QPalette, QIcon, QPixmap, QKeySequence

# 定义状态及其对应的颜色
STATUSES = {
    "not start": QColor("#9E9E9E"),  # 灰色
    "sim": QColor("#2196F3"),        # 蓝色
    "on-going": QColor("#FF9800"),   # 橙色
    "complete": QColor("#4CAF50"),   # 绿色
    "debug": QColor("#F44336")       # 红色
}

class StatusListWidgetItem(QListWidgetItem):
    """带有状态的列表项"""
    def __init__(self, text, status="not start", parent=None):
        super().__init__(text, parent)
        self.setStatus(status)
    
    def setStatus(self, status):
        """设置项的状态"""
        if status in STATUSES:
            self.setData(Qt.UserRole, status)
    
    def getStatus(self):
        """获取项的状态"""
        return self.data(Qt.UserRole)

class StatusItemDelegate(QStyledItemDelegate):
    """自定义项委托，用于绘制圆形状态指示器，支持QSS样式"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._circle_radius = 8
        self._margin = 5
        
    def paint(self, painter, option, index):
        # 使用QStyle绘制背景，确保QSS样式生效
        self.parent().style().drawControl(QStyle.CE_ItemViewItem, option, painter, self.parent())
        
        # 获取数据和状态
        text = index.data(Qt.DisplayRole)
        status = index.data(Qt.UserRole) or "not start"
        
        painter.save()
        
        # 绘制状态圆圈
        if status in STATUSES:
            color = STATUSES[status]
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(Qt.NoPen))
            
            circle_x = option.rect.left() + self._margin * 2
            circle_y = option.rect.center().y()
            painter.drawEllipse(QPoint(circle_x, circle_y), self._circle_radius, self._circle_radius)
        
        # 绘制文本 - 使用QSS定义的文本颜色
        text_x = option.rect.left() + self._circle_radius * 2 + self._margin * 3
        text_rect = QRect(text_x, option.rect.top(), 
                          option.rect.width() - text_x - self._margin, 
                          option.rect.height())
        
        # 根据选择状态确定文本颜色
        if option.state & QStyle.State_Selected:
            painter.setPen(option.palette.highlightedText().color())
        else:
            painter.setPen(option.palette.text().color())
            
        painter.drawText(text_rect, Qt.AlignVCenter, text)
        painter.restore()
    
    def sizeHint(self, option, index):
        # 设置项的高度
        return QSize(200, 30)
    
    def editorEvent(self, event, model, option, index):
        """处理编辑事件，检测点击状态圆圈"""
        if event.type() == event.MouseButtonRelease and event.button() == Qt.LeftButton:
            # 检查是否点击了圆圈区域
            circle_x = option.rect.left() + self._margin * 2
            circle_y = option.rect.center().y()
            circle_rect = QRect(
                circle_x - self._circle_radius, 
                circle_y - self._circle_radius,
                self._circle_radius * 2, 
                self._circle_radius * 2
            )
            
            if circle_rect.contains(event.pos()):
                # 显示状态选择菜单
                self.showStatusMenu(event.globalPos(), model, index)
                return True
        return super().editorEvent(event, model, option, index)
    
    def _createCircleIcon(self, color, size):
        """创建一个指定颜色和大小的圆形图标"""
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)  # 填充透明背景
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)  # 抗锯齿
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.NoPen)
        
        # 在pixmap上绘制一个填充的椭圆
        painter.drawEllipse(0, 0, size, size)
        
        painter.end()  # 结束绘制
        
        return QIcon(pixmap)
    
    def showStatusMenu(self, pos, model, index):
        """显示状态选择菜单，带有彩色圆圈图标"""
        menu = QMenu()
        current_status = index.data(Qt.UserRole) or "not start"
        
        # 定义图标大小
        icon_size = 16
        
        for status, color in STATUSES.items():
            # 创建彩色圆圈图标
            icon = self._createCircleIcon(color, icon_size)
            
            # 创建带有图标的动作
            action = QAction(icon, status, menu)
            action.setData(status)
            if status == current_status:
                action.setCheckable(True)
                action.setChecked(True)
            menu.addAction(action)
        
        selected_action = menu.exec_(pos)
        if selected_action:
            new_status = selected_action.data()
            model.setData(index, new_status, Qt.UserRole)

class PerformanceListWidget(QListWidget):
    """高性能自定义ListWidget，兼容标准QListWidget API和QSS样式"""
    def __init__(self, parent=None):
        super().__init__(parent)
        # 设置自定义委托
        self.setItemDelegate(StatusItemDelegate(self))
        self.setSelectionMode(self.SingleSelection)
        self.setAlternatingRowColors(True)
        
        # 设置对象名称，以便在QSS中引用
        self.setObjectName("performanceListWidget")
        
    def addItems(self, count):
        """批量添加项目"""
        self.setUpdatesEnabled(False)  # 禁用更新以提高性能
        for i in range(count):
            # 随机分配初始状态
            import random
            status = random.choice(list(STATUSES.keys()))
            item = StatusListWidgetItem(f"Item {self.count() + 1}", status)
            self.addItem(item)
        self.setUpdatesEnabled(True)   # 重新启用更新
        
    def addItemWithStatus(self, text, status="not start"):
        """添加带状态的项"""
        item = StatusListWidgetItem(text, status)
        self.addItem(item)
        return item
    
    def getItemStatus(self, row):
        """获取指定行的状态"""
        item = self.item(row)
        if item:
            return item.getStatus()
        return None
    
    def setItemStatus(self, row, status):
        """设置指定行的状态"""
        item = self.item(row)
        if item:
            item.setStatus(status)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("高性能兼容ListWidget性能对比 (支持QSS热重载和主题切换)")
        self.setGeometry(100, 100, 1000, 600)
        
        # 主题状态
        self.is_dark_theme = False
        self.current_style_file = "styles.qss"
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 创建控制按钮区域
        controls_layout = QHBoxLayout()
        
        # 添加功能按钮
        self.addButton = QPushButton("添加1000项")
        self.addButton.clicked.connect(self.addItems)
        
        self.clearButton = QPushButton("清空列表")
        self.clearButton.clicked.connect(self.clearLists)
        
        self.reloadStyleButton = QPushButton("热重载样式 (F5)")
        self.reloadStyleButton.clicked.connect(self.reloadStyles)
        
        self.themeButton = QPushButton("切换主题 (F6)")
        self.themeButton.clicked.connect(self.toggleTheme)
        
        self.timeLabel = QLabel("准备就绪")
        self.timeLabel.setObjectName("timeLabel")
        
        # 添加到布局
        controls_layout.addWidget(self.addButton)
        controls_layout.addWidget(self.clearButton)
        controls_layout.addWidget(self.reloadStyleButton)
        controls_layout.addWidget(self.themeButton)
        controls_layout.addWidget(self.timeLabel)
        controls_layout.addStretch()
        
        main_layout.addLayout(controls_layout)
        
        # 创建分割器，用于左右布局
        splitter = QSplitter(Qt.Horizontal)
        
        # 创建自定义ListWidget
        self.customWidget = PerformanceListWidget()
        
        # 创建标准ListWidget
        self.standardWidget = QListWidget()
        
        # 创建左侧容器
        left_container = QFrame()
        left_container.setObjectName("leftContainer")
        left_layout = QVBoxLayout(left_container)
        left_layout.addWidget(QLabel("自定义高性能ListWidget (兼容API和QSS)"))
        left_layout.addWidget(self.customWidget)
        
        # 创建右侧容器
        right_container = QFrame()
        right_container.setObjectName("rightContainer")
        right_layout = QVBoxLayout(right_container)
        right_layout.addWidget(QLabel("标准ListWidget"))
        right_layout.addWidget(self.standardWidget)
        
        # 添加到分割器
        splitter.addWidget(left_container)
        splitter.addWidget(right_container)
        splitter.setSizes([500, 500])
        
        main_layout.addWidget(splitter)
        
        # 添加快捷键
        self.setupShortcuts()
        
        # 应用初始样式
        self.loadStyles()
        
        # 初始化添加一些项目
        self.addItems()
    
    def setupShortcuts(self):
        """设置快捷键"""
        # F5 热重载样式
        QShortcut(QKeySequence("F5"), self).activated.connect(self.reloadStyles)
        
        # F6 切换主题
        QShortcut(QKeySequence("F6"), self).activated.connect(self.toggleTheme)
        
        # Ctrl+R 热重载样式
        QShortcut(QKeySequence("Ctrl+R"), self).activated.connect(self.reloadStyles)
        
        # Ctrl+T 切换主题
        QShortcut(QKeySequence("Ctrl+T"), self).activated.connect(self.toggleTheme)
    
    def loadStyles(self):
        """加载QSS样式文件"""
        try:
            if os.path.exists(self.current_style_file):
                file = QFile(self.current_style_file)
                if file.open(QFile.ReadOnly | QFile.Text):
                    stream = QTextStream(file)
                    style = stream.readAll()
                    self.setStyleSheet(style)
                    file.close()
                    
                    theme_name = "暗色" if self.is_dark_theme else "亮色"
                    self.timeLabel.setText(f"样式已加载 ({theme_name}主题)")
                else:
                    self.fallbackStyle()
            else:
                self.fallbackStyle()
        except Exception as e:
            print(f"加载样式文件失败: {e}")
            self.fallbackStyle()
    
    def fallbackStyle(self):
        """备用样式（当文件不存在时使用）"""
        style = """
        QMainWindow {
            background-color: #f0f0f0;
        }
        QPushButton {
            background-color: #007acc;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #005a9e;
        }
        """
        self.setStyleSheet(style)
        self.timeLabel.setText("使用备用样式")
    
    def reloadStyles(self):
        """热重载样式"""
        self.timeLabel.setText("正在重载样式...")
        QApplication.processEvents()
        
        self.loadStyles()
        
        # 强制刷新所有部件
        self.update()
        self.customWidget.update()
        self.standardWidget.update()
        
        self.timeLabel.setText("样式重载完成!")
    
    def toggleTheme(self):
        """切换亮色/暗色主题"""
        self.is_dark_theme = not self.is_dark_theme
        
        if self.is_dark_theme:
            self.current_style_file = "c:/Users/Canvas/Desktop/pyqttest/styles_dark.qss"
            self.timeLabel.setText("切换到暗色主题")
        else:
            self.current_style_file = "c:/Users/Canvas/Desktop/pyqttest/styles.qss"
            self.timeLabel.setText("切换到亮色主题")
        
        # 重新加载样式
        self.loadStyles()
        
        # 更新按钮文本
        theme_text = "切换到亮色主题 (F6)" if self.is_dark_theme else "切换到暗色主题 (F6)"
        self.themeButton.setText(theme_text)
    
    def addItems(self):
        """添加项目到两个列表并测量时间"""
        count = 1000
        self.timeLabel.setText("正在添加项目...")
        QApplication.processEvents()  # 更新UI
        
        # 测量自定义ListWidget的性能
        start_time = time.time()
        self.customWidget.addItems(count)
        custom_time = time.time() - start_time
        
        # 测量标准ListWidget的性能
        start_time = time.time()
        self.standardWidget.clear()
        for i in range(count):
            self.standardWidget.addItem(f"Item {i + 1}")
        standard_time = time.time() - start_time
        
        self.timeLabel.setText(f"添加{count}项 - 自定义: {custom_time:.4f}秒, 标准: {standard_time:.4f}秒")
    
    def clearLists(self):
        """清空两个列表"""
        self.timeLabel.setText("正在清空列表...")
        QApplication.processEvents()
        
        start_time = time.time()
        self.customWidget.clear()
        custom_time = time.time() - start_time
        
        start_time = time.time()
        self.standardWidget.clear()
        standard_time = time.time() - start_time
        
        self.timeLabel.setText(f"清空列表 - 自定义: {custom_time:.4f}秒, 标准: {standard_time:.4f}秒")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用程序样式
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

