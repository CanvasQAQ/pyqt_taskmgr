from PyQt5.QtWidgets import QListWidget, QListWidgetItem, QMessageBox, QWidget, QLabel, QHBoxLayout, QPushButton, QToolTip, QVBoxLayout, QSizePolicy
from PyQt5.QtCore import Qt, pyqtSignal, QSize, QRect, QTimer
from PyQt5.QtGui import QPainter, QColor, QLinearGradient, QPixmap, QIcon, QCursor

class TaskList(QListWidget):
    """任务列表UI组件"""
    
    task_selection_changed = pyqtSignal(str)  # task_id
    
    def __init__(self, task_manager):
        super().__init__()
        self.task_manager = task_manager
        self.current_selected_item = None
        self.setup_ui()
        
        # 连接任务管理器的信号
        self.task_manager.task_added.connect(self.on_task_added)
        self.task_manager.task_removed.connect(self.on_task_removed)
        self.task_manager.task_status_changed.connect(self.on_task_status_changed)

    def setup_ui(self):
        """设置UI样式和属性"""
        self.setStyleSheet("""
            QListWidget {
                background-color: #f9f9f9;
                border: 1px solid #ccc;
                outline: 0;
            }
            QListWidget::item {
                padding: 0px;
                margin: 2px;
                border: none;
                background: transparent;
            }
            QListWidget::item:selected {
                background-color: transparent;
                border: none;
            }
            QListWidget::item:hover {
                background-color: transparent;
            }
        """)
        
        # 设置选择模式为单选
        self.setSelectionMode(QListWidget.SingleSelection)
        self.setFocusPolicy(Qt.NoFocus)
        self.setMinimumWidth(160)  # 设置最小宽度
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    def on_task_added(self, task_id, thread_obj):
        """处理任务添加事件"""
        item = QListWidgetItem()
        widget = TaskItemWidget(thread_obj, self.delete_task)
        
        # 连接点击信号
        widget.clicked.connect(self.on_task_item_clicked)
        
        item.setData(Qt.UserRole, task_id)
        item.setSizeHint(QSize(self.width(), 24))  # 设置item大小为列表宽度
        self.addItem(item)
        self.setItemWidget(item, widget)
        self.update_item_sizes()
    def resizeEvent(self, event):
        """处理列表大小变化时，更新所有item的大小"""
        super().resizeEvent(event)
        self.update_item_sizes()

    def update_item_sizes(self):
        """更新所有item的大小以匹配列表宽度（考虑滚动条）"""
        # 计算可用宽度（减去垂直滚动条的宽度和边距）
        if self.verticalScrollBar().isVisible():
            # 获取滚动条宽度，加上一些边距缓冲
            scrollbar_width = self.verticalScrollBar().width() + 4  # 额外2像素边距
            available_width = self.viewport().width() - scrollbar_width
        else:
            available_width = self.viewport().width()
        
        # 确保宽度不会太小
        available_width = max(100, available_width)
        
        for i in range(self.count()):
            item = self.item(i)
            widget = self.itemWidget(item)
            if widget:
                # 设置item和widget的尺寸
                item.setSizeHint(QSize(available_width, 24))
                widget.setFixedWidth(available_width)
                
                # 如果widget有更新文本的方法，调用它
                if hasattr(widget, 'update_command_text'):
                    widget.update_command_text()
    def on_task_removed(self, task_id):
        """处理任务移除事件"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                self.takeItem(i)
                break
        self.select_last()

    def on_task_status_changed(self, task_id):
        # print("status changed")
        """处理任务状态变化事件"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                widget = self.itemWidget(item)
                widget.update_status()
                break
    def is_widget_valid(self, widget):
        """检查widget是否仍然有效（未被删除）"""
        for i in range(self.count()):
            item = self.item(i)
            if self.itemWidget(item) == widget:
                return True
        return False
    def on_task_item_clicked(self, clicked_widget):
        """处理任务项点击事件"""
        if (self.current_selected_item and 
            not self.is_widget_valid(self.current_selected_item)):
            self.current_selected_item = None
        # 找到对应的QListWidgetItem
        for i in range(self.count()):
            item = self.item(i)
            widget = self.itemWidget(item)
            
            if widget == clicked_widget:
                task_id = item.data(Qt.UserRole)
                self.task_manager.refresh_task_status(task_id)
                widget.update_status()
                # 如果点击的是当前已选中的项目，则不处理
                if widget == self.current_selected_item:
                    return
                
                # 取消之前选中的项目
                if self.current_selected_item:
                    self.current_selected_item.set_selected(False)
                
                # 设置新的选中项目
                clicked_widget.set_selected(True)
                self.current_selected_item = clicked_widget
                
                # 设置QListWidget的选中状态（用于键盘导航）
                self.setCurrentItem(item)
                
                # 通知任务管理器选中状态变化
                self.task_manager.set_selected_task(task_id)
                self.task_selection_changed.emit(task_id)
                break

    def delete_task(self, widget):
        """删除任务"""
        for i in range(self.count()):
            item = self.item(i)
            if self.itemWidget(item) == widget:
                task_id = item.data(Qt.UserRole)
                is_current_selected = (self.current_selected_item == widget)
                # if self.current_selected_item == widget:
                #     self.current_selected_item = None
                # 检查任务是否正在运行
                thread = self.task_manager.workers[task_id]
                if getattr(thread, "_running", False):
                    # 显示警告消息
                    reply = QMessageBox.question(
                        self, 
                        "确认终止",
                        "任务正在运行，确定要终止吗？",
                        QMessageBox.Yes | QMessageBox.No,
                        QMessageBox.No
                    )
                    
                    if reply == QMessageBox.Yes:
                        # 委托给任务管理器处理
                        self.task_manager.terminate_task(task_id)
                        self.task_manager.delete_task(task_id)
                        self.after_task_deletion(is_current_selected, i)
                else:
                    # 直接删除已完成的任务
                    self.task_manager.delete_task(task_id)
                    self.after_task_deletion(is_current_selected, i)
                break
    def after_task_deletion(self, was_current_selected, deleted_index):
        """任务删除后的处理"""
        # 清理输出窗口
        # self.clear_output_window()
        
        # 如果删除的是当前选中的任务，尝试选中下一个任务
        if was_current_selected:
            self.select_next_task_after_deletion(deleted_index)
        # 重置当前选中项引用
    def select_last(self):
        """选中列表中的最后一个任务（如果列表不为空）"""
        # 获取列表中的任务数量
        task_count = self.count()
        
        if task_count == 0:
            # 列表为空，不进行任何操作
            self.task_selection_changed.emit(None)
            return
        
        # 获取最后一个任务的索引
        last_index = task_count - 1
        
        # 获取最后一个任务项
        item = self.item(last_index)
        if item:
            widget = self.itemWidget(item)
            if widget:
                # 模拟点击这个任务项
                self.on_task_item_clicked(widget)
                
                # 直接设置选中状态
                self.setCurrentItem(item)
                widget.set_selected(True)
                self.current_selected_item = widget
                
                # 通知任务管理器
                task_id = item.data(Qt.UserRole)
                self.task_manager.set_selected_task(task_id)
                self.task_selection_changed.emit(task_id)
                
                # 确保最后一个任务可见（滚动到视图）
                self.scrollToItem(item)

    def select_next_task_after_deletion(self, deleted_index):
        """在删除后选择下一个可用的任务"""
        # 获取剩余的任务数量
        remaining_count = self.count()
        
        if remaining_count == 0:
            # 没有任务了，什么都不做
            self.task_selection_changed.emit(None)
        
        # 计算要选择的任务索引
        if deleted_index >= remaining_count:
            # 如果删除的是最后一个，选择新的最后一个
            select_index = remaining_count - 1
        else:
            # 选择原来位置的下一个（或原来的位置，如果后面有任务）
            select_index = deleted_index
        
        # 获取要选择的任务项
        item = self.item(select_index)
        if item:
            widget = self.itemWidget(item)
            if widget:
                # 模拟点击这个任务项
                self.on_task_item_clicked(widget)
                
                # 也可以直接设置选中状态
                self.setCurrentItem(item)
                widget.set_selected(True)
                self.current_selected_item = widget
                
                # 通知任务管理器
                task_id = item.data(Qt.UserRole)
                self.task_manager.set_selected_task(task_id)
                self.task_selection_changed.emit(task_id)
    def clear_finished_tasks(self):
        """清除已完成的任务"""
        self.task_manager.clear_finished_tasks()

    def get_selected_task(self):
        """获取当前选中的任务"""
        return self.task_manager.get_selected_task()

    def get_selected_task_key(self):
        """获取当前选中任务的key"""
        return self.task_manager.current_selected_key

    def update_all_task_statuses(self):
        """更新所有任务的状态显示"""
        for i in range(self.count()):
            widget = self.itemWidget(self.item(i))
            widget.update_status()

    def keyPressEvent(self, event):
        """处理键盘事件"""
        if event.key() in (Qt.Key_Up, Qt.Key_Down):
            super().keyPressEvent(event)
            current_item = self.currentItem()
            if current_item:
                widget = self.itemWidget(current_item)
                self.on_task_item_clicked(widget)
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        """处理鼠标点击事件"""
        super().mousePressEvent(event)
        item = self.itemAt(event.pos())
        if item:
            widget = self.itemWidget(item)
            self.on_task_item_clicked(widget)

    def select_task(self, task_id):
        """选中指定任务"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                widget = self.itemWidget(item)
                self.on_task_item_clicked(widget)
                return True
        return False

    def get_item_by_task_id(self, task_id):
        """根据task_id获取QListWidgetItem"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                return item
        return None

class TaskItemWidget(QWidget):
    clicked = pyqtSignal(object)
    
    def __init__(self, thread_obj, delete_callback):
        super().__init__()
        self.thread = thread_obj
        self.delete_callback = delete_callback
        self.confirming_delete = False
        self.is_hovered = False
        self.is_selected = False
        self.mouse_in_delete_area = False
        
        # 设置固定高度和鼠标跟踪
        self.setFixedHeight(24)
        # self.setMinimumWidth(160)
        self.setMouseTracking(True)
        
        # 创建主布局
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(8, 0, 4, 0)  # 减少右侧边距
        main_layout.setSpacing(4)  # 减少间距
        
        # 命令标签 - 可伸缩
        self.cmd_label = QLabel(self.truncate_command(thread_obj.command))
        self.cmd_label.setToolTip(thread_obj.command)
        self.cmd_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.cmd_label.setObjectName("cmdLabel")
        main_layout.addWidget(self.cmd_label, 1)  # 设置拉伸因子为1
        self.delete_btn = QPushButton()
        self.delete_btn.setFixedSize(16, 16)
        self.delete_btn.setIcon(QIcon("./icons/delete.svg"))
        self.delete_btn.setIconSize(QSize(12, 12))
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.setVisible(False)
        self.delete_btn.clicked.connect(self.handle_delete_click)
        self.delete_btn.setCursor(Qt.PointingHandCursor)
        main_layout.addWidget(self.delete_btn)
        # 状态图标 - 固定在右侧
        self.status_btn = QPushButton()
        self.status_btn.setFixedSize(16, 16)
        self.status_btn.setIcon(self.get_status_icon())
        self.status_btn.setIconSize(QSize(12, 12))
        self.status_btn.setObjectName("statusBtn")
        self.status_btn.setCursor(Qt.ArrowCursor)
        main_layout.addWidget(self.status_btn)
        
        # 删除按钮 - 悬停时显示

        # 确认删除按钮
        self.confirm_btn = QPushButton()
        self.confirm_btn.setFixedSize(16, 16)
        self.confirm_btn.setIcon(QIcon("./icons/check.svg"))
        self.confirm_btn.setIconSize(QSize(12, 12))
        self.confirm_btn.setVisible(False)
        self.confirm_btn.setObjectName("confirmBtn")
        self.confirm_btn.clicked.connect(self.confirm_delete)
        self.confirm_btn.setCursor(Qt.PointingHandCursor)
        
        # 取消按钮
        self.cancel_btn = QPushButton()
        self.cancel_btn.setFixedSize(16, 16)
        self.cancel_btn.setIcon(QIcon("./icons/close.svg"))
        self.cancel_btn.setIconSize(QSize(12, 12))
        self.cancel_btn.setVisible(False)
        self.cancel_btn.setObjectName("cancelBtn")
        self.cancel_btn.clicked.connect(self.cancel_delete)
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        
        # 将按钮添加到布局中但不显示
        
        main_layout.addWidget(self.confirm_btn)
        main_layout.addWidget(self.cancel_btn)
        
        # 应用样式
        self.apply_styles()
        
        # 设置初始状态
        self.update_buttons_visibility()

    def apply_styles(self):
        self.setStyleSheet("""
            TaskItemWidget {
                background-color: #ffffff;
                border: none;
                border-radius: 4px;
            }
            TaskItemWidget:hover {
                background-color: #f5f5f5;
            }
            #cmdLabel {
                font-size: 14px;
                color: #2f2f2f;
                background: transparent;
                padding: 2px;
                margin: 0;
            }
            #statusBtn, #deleteBtn, #confirmBtn, #cancelBtn {
                border: none;
                background-color: transparent;
                border-radius: 3px;
                padding: 0px;
                margin: 0px;
                min-width: 16px;
                max-width: 16px;
            }
            #deleteBtn:hover {
                background-color: #e0e0e0;
            }
            #confirmBtn:hover {
                background-color: #4caf50;
            }
            #cancelBtn:hover {
                background-color: #f44336;
            }
        """)

    def truncate_command(self, cmd):
        """根据可用宽度截断命令文本"""
        available_width = self.width() - 60  # 减去边距和按钮空间
        avg_char_width = 6  # 平均字符宽度
        max_chars = max(8, available_width // avg_char_width)
        
        if len(cmd) <= max_chars:
            return cmd
        else:
            return cmd[:max_chars-3] + "..."

    def get_status_icon(self):
        color_map = {
            "_running": "#2196F3",
            "_finished": "#4CAF50",
            "_terminaled": "#FF9800",
            "_failed": "#F44336"
        }
        status = self.thread._status() if hasattr(self.thread, "_status") else "unknown"
        color = color_map.get(status, "#9E9E9E")
        # print(status)
        pixmap = QPixmap(16, 16)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(0, 0, 16, 16)
        painter.end()
        return QIcon(pixmap)

    def resizeEvent(self, event):
        """处理窗口大小变化"""
        super().resizeEvent(event)
        self.update_command_text()

    def update_command_text(self):
        """更新命令文本显示"""
        self.cmd_label.setText(self.truncate_command(self.thread.command))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        if self.is_selected:
            gradient = QLinearGradient(0, 0, 0, self.height())
            gradient.setColorAt(0, QColor("#f8f0fc"))
            gradient.setColorAt(1, QColor("#f0e0f8"))
            painter.fillRect(rect, gradient)
        elif self.is_hovered:
            painter.fillRect(rect, QColor("#fafafa"))
        else:
            painter.fillRect(rect, QColor("#ffffff"))
        
        if self.is_selected:
            # 创建圆角矩形
            indicator_rect = QRect(0, 2, 4, self.height() - 4)  # 稍微加宽一点以便看到圆角效果
            
            # 使用圆角矩形绘制
            painter.setRenderHint(QPainter.Antialiasing)  # 开启抗锯齿
            painter.setBrush(QColor("#9C27B0"))
            painter.setPen(Qt.NoPen)  # 无边框
            painter.drawRoundedRect(indicator_rect, 2, 2)  # 圆角半径为3

        
        if not self.is_selected:
            line_rect = QRect(1, self.height() - 1, self.width() - 1, 1)
            painter.fillRect(line_rect, QColor("#eeeeee"))
        
        painter.end()

    def enterEvent(self, event):
        self.is_hovered = True
        self.update_buttons_visibility()
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.is_hovered = False
        self.mouse_in_delete_area = False
        self.update_buttons_visibility()
        self.update()
        super().leaveEvent(event)

    def mouseMoveEvent(self, event):
        # 检测鼠标是否在整个widget内（简化逻辑）
        self.mouse_in_delete_area = True  # 只要在widget内就显示删除按钮
        self.update_buttons_visibility()
        super().mouseMoveEvent(event)

    def update_buttons_visibility(self):
        """更新按钮可见性"""
        if hasattr(self.thread, "_running") and self.thread._running:
            self.status_btn.setVisible(False)
            self.delete_btn.setVisible(False)
            self.confirm_btn.setVisible(False)
            self.cancel_btn.setVisible(True)
        elif self.confirming_delete:
            self.status_btn.setVisible(False)
            self.delete_btn.setVisible(False)
            self.confirm_btn.setVisible(True)
            self.cancel_btn.setVisible(True)
        else:
            self.status_btn.setVisible(True)
            # 悬停时显示删除按钮，否则隐藏
            self.delete_btn.setVisible(self.is_hovered)
            self.confirm_btn.setVisible(False)
            self.cancel_btn.setVisible(False)

    def mousePressEvent(self, event):
        self.clicked.emit(self)
        super().mousePressEvent(event)

    def handle_delete_click(self):
        # if hasattr(self.thread, "_running") and self.thread._running:
        #     QToolTip.showText(self.mapToGlobal(self.delete_btn.pos()), "请先终止任务")
        #     # return
            
        self.confirming_delete = True
        self.update_buttons_visibility()

    def confirm_delete(self):
        self.delete_callback(self)

    def cancel_delete(self):
        if self.confirming_delete == True:
            self.confirming_delete = False
            self.update_buttons_visibility()

    def set_selected(self, selected):
        self.is_selected = selected
        self.update()

    def update_status(self):
        """更新状态图标"""
        # print(f"update_status{ self.get_status_icon()}")
        self.status_btn.setIcon(self.get_status_icon())
        self.update()
