from PyQt5.QtWidgets import (QListWidget, QListWidgetItem, QMessageBox, QWidget, QLabel,
                             QHBoxLayout, QPushButton, QToolTip, QVBoxLayout, QSizePolicy,
                             QTextBrowser, QLineEdit, QMenu, QApplication, QGridLayout,
                             QGroupBox, QScrollArea, QTextEdit)
from PyQt5.QtCore import Qt, pyqtSignal, QSize, QRect, QTimer
from PyQt5.QtGui import QPainter, QColor, QLinearGradient, QPixmap, QIcon, QCursor

class TaskList(QListWidget):
    """Task list UI component"""

    task_selection_changed = pyqtSignal(str)

    def __init__(self, task_manager):
        super().__init__()
        self.task_manager = task_manager
        self.current_selected_item = None
        self.setup_ui()
        self.setup_context_menu()

        self.task_manager.task_added.connect(self.on_task_added)
        self.task_manager.task_removed.connect(self.on_task_removed)
        self.task_manager.task_status_changed.connect(self.on_task_status_changed)

    def setup_ui(self):
        """Setup UI style and properties"""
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

        self.setSelectionMode(QListWidget.SingleSelection)
        self.setFocusPolicy(Qt.NoFocus)
        self.setMinimumWidth(160)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

    def on_task_added(self, task_id, thread_obj):
        """Handle task added event"""
        item = QListWidgetItem()
        widget = TaskItemWidget(thread_obj, self.delete_task, self.terminate_task)
        widget.clicked.connect(self.on_task_item_clicked)

        item.setData(Qt.UserRole, task_id)
        item.setSizeHint(QSize(self.width(), 24))
        self.addItem(item)
        self.setItemWidget(item, widget)
        self.update_item_sizes()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_item_sizes()

    def update_item_sizes(self):
        """Update all item sizes to match list width"""
        if self.verticalScrollBar().isVisible():
            scrollbar_width = self.verticalScrollBar().width() + 4
            available_width = self.viewport().width() - scrollbar_width
        else:
            available_width = self.viewport().width()

        available_width = max(100, available_width)

        for i in range(self.count()):
            item = self.item(i)
            widget = self.itemWidget(item)
            if widget:
                item.setSizeHint(QSize(available_width, 24))
                widget.setFixedWidth(available_width)
                if hasattr(widget, 'update_command_text'):
                    widget.update_command_text()

    def on_task_removed(self, task_id):
        """Handle task removed event"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                self.takeItem(i)
                break
        self.select_last()

    def on_task_status_changed(self, task_id):
        """Handle task status changed event"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                widget = self.itemWidget(item)
                widget.update_status()
                break

    def is_widget_valid(self, widget):
        """Check if widget is still valid"""
        for i in range(self.count()):
            item = self.item(i)
            if self.itemWidget(item) == widget:
                return True
        return False

    def on_task_item_clicked(self, clicked_widget):
        """Handle task item click event"""
        if (self.current_selected_item and
            not self.is_widget_valid(self.current_selected_item)):
            self.current_selected_item = None

        for i in range(self.count()):
            item = self.item(i)
            widget = self.itemWidget(item)

            if widget == clicked_widget:
                task_id = item.data(Qt.UserRole)
                self.task_manager.refresh_task_status(task_id)
                widget.update_status()

                if widget == self.current_selected_item:
                    return

                if self.current_selected_item:
                    self.current_selected_item.set_selected(False)

                clicked_widget.set_selected(True)
                self.current_selected_item = clicked_widget
                self.setCurrentItem(item)
                self.task_manager.set_selected_task(task_id)
                self.task_selection_changed.emit(task_id)
                break

    def terminate_task(self, widget):
        """Terminate task"""
        for i in range(self.count()):
            item = self.item(i)
            if self.itemWidget(item) == widget:
                task_id = item.data(Qt.UserRole)
                thread = self.task_manager.workers[task_id]
                if getattr(thread, "_running", False):
                    msg_box = QMessageBox()
                    msg_box.setWindowTitle("Confirm Termination")
                    msg_box.setText("Are you sure you want to terminate this task?")
                    msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
                    msg_box.setDefaultButton(QMessageBox.No)
                    self.center_dialog(msg_box)

                    if msg_box.exec_() == QMessageBox.Yes:
                        self.task_manager.terminate_task(task_id)
                break

    def center_dialog(self, dialog):
        """Center dialog on current window"""
        window_geometry = self.geometry()
        window_center = window_geometry.center()
        dialog_size = dialog.sizeHint()
        dialog_x = window_center.x() - dialog_size.width() // 2
        dialog_y = window_center.y() - dialog_size.height() // 2
        dialog.move(dialog_x, dialog_y)

    def delete_task(self, widget):
        """Delete task"""
        for i in range(self.count()):
            item = self.item(i)
            if self.itemWidget(item) == widget:
                task_id = item.data(Qt.UserRole)
                is_current_selected = (self.current_selected_item == widget)
                thread = self.task_manager.workers[task_id]

                # 检查是否为系统任务（不可删除）
                if self.task_manager.is_system_task(task_id):
                    QMessageBox.warning(
                        self,
                        "系统任务",
                        "系统监控任务不能被删除"
                    )
                    return

                if getattr(thread, "_running", False):
                    reply = QMessageBox.question(
                        self,
                        "Confirm Deletion",
                        "Task is running, are you sure you want to delete?",
                        QMessageBox.Yes | QMessageBox.No,
                        QMessageBox.No
                    )
                    if reply == QMessageBox.Yes:
                        self.task_manager.terminate_task(task_id)
                        self.task_manager.delete_task(task_id)
                        self.after_task_deletion(is_current_selected, i)
                else:
                    self.task_manager.delete_task(task_id)
                    self.after_task_deletion(is_current_selected, i)
                break

    def after_task_deletion(self, was_current_selected, deleted_index):
        """Handle after task deletion"""
        if was_current_selected:
            self.select_next_task_after_deletion(deleted_index)

    def select_last(self):
        """Select last task in list"""
        task_count = self.count()
        if task_count == 0:
            self.task_selection_changed.emit(None)
            return

        last_index = task_count - 1
        item = self.item(last_index)
        if item:
            widget = self.itemWidget(item)
            if widget:
                self.on_task_item_clicked(widget)
                self.setCurrentItem(item)
                widget.set_selected(True)
                self.current_selected_item = widget
                task_id = item.data(Qt.UserRole)
                self.task_manager.set_selected_task(task_id)
                self.task_selection_changed.emit(task_id)
                self.scrollToItem(item)

    def select_next_task_after_deletion(self, deleted_index):
        """Select next available task after deletion"""
        remaining_count = self.count()
        if remaining_count == 0:
            self.task_selection_changed.emit(None)
            return

        if deleted_index >= remaining_count:
            select_index = remaining_count - 1
        else:
            select_index = deleted_index

        item = self.item(select_index)
        if item:
            widget = self.itemWidget(item)
            if widget:
                self.on_task_item_clicked(widget)
                self.setCurrentItem(item)
                widget.set_selected(True)
                self.current_selected_item = widget
                task_id = item.data(Qt.UserRole)
                self.task_manager.set_selected_task(task_id)
                self.task_selection_changed.emit(task_id)

    def clear_finished_tasks(self):
        """Clear finished tasks"""
        self.task_manager.clear_finished_tasks()

    def get_selected_task(self):
        """Get current selected task"""
        return self.task_manager.get_selected_task()

    def get_selected_task_key(self):
        """Get current selected task key"""
        return self.task_manager.current_selected_key

    def update_all_task_statuses(self):
        """Update all task status displays"""
        for i in range(self.count()):
            widget = self.itemWidget(self.item(i))
            widget.update_status()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Up, Qt.Key_Down):
            super().keyPressEvent(event)
            current_item = self.currentItem()
            if current_item:
                widget = self.itemWidget(current_item)
                self.on_task_item_clicked(widget)
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        item = self.itemAt(event.pos())
        if item:
            widget = self.itemWidget(item)
            self.on_task_item_clicked(widget)

    def select_task(self, task_id):
        """Select specified task"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                widget = self.itemWidget(item)
                self.on_task_item_clicked(widget)
                return True
        return False

    def get_item_by_task_id(self, task_id):
        """Get QListWidgetItem by task_id"""
        for i in range(self.count()):
            item = self.item(i)
            if item.data(Qt.UserRole) == task_id:
                return item
        return None

    def setup_context_menu(self):
        """Setup right-click context menu"""
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def show_context_menu(self, position):
        """Show context menu"""
        item = self.itemAt(position)
        if not item:
            return

        task_id = item.data(Qt.UserRole)
        worker = self.task_manager.workers.get(task_id)
        if not worker or not hasattr(worker, '_running') or not worker._running:
            return

        menu = QMenu(self)
        input_menu = menu.addMenu("Send Input")

        presets = ["Enter", "Y", "N", "Yes", "No", "Continue", "Cancel"]
        for preset in presets:
            action = input_menu.addAction(preset)
            action.triggered.connect(
                lambda checked, t_id=task_id, text=preset:
                self.send_input_to_task(t_id, text)
            )

        custom_action = input_menu.addAction("Custom Input...")
        custom_action.triggered.connect(
            lambda: self.show_custom_input_dialog(task_id)
        )

        menu.exec_(self.mapToGlobal(position))

    def send_input_to_task(self, task_id, input_text):
        """Send input to task"""
        self.task_manager.send_input_to_task(task_id, input_text)

    def show_custom_input_dialog(self, task_id):
        """Show custom input dialog"""
        from PyQt5.QtWidgets import QInputDialog
        text, ok = QInputDialog.getText(
            self,
            "Send Input",
            f"Send input to task {task_id}:",
            QLineEdit.Normal
        )
        if ok and text:
            self.send_input_to_task(task_id, text)

class TaskItemWidget(QWidget):
    """Task item widget for task list"""

    clicked = pyqtSignal(object)

    def __init__(self, thread_obj, delete_callback, terminate_callback):
        super().__init__()
        self.thread = thread_obj
        self.delete_callback = delete_callback
        self.terminate_callback = terminate_callback
        self.confirming_delete = False
        self.is_hovered = False
        self.is_selected = False
        self.mouse_in_delete_area = False

        self.setFixedHeight(24)
        self.setMouseTracking(True)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(8, 0, 4, 0)
        main_layout.setSpacing(4)

        # Use alias if available, otherwise use command
        display_text = getattr(thread_obj, 'alias', None) or self.truncate_command(thread_obj.command)
        self.cmd_label = QLabel(display_text)
        self.cmd_label.setToolTip(thread_obj.command)  # Always show full command in tooltip
        self.cmd_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.cmd_label.setObjectName("cmdLabel")
        main_layout.addWidget(self.cmd_label, 1)

        self.cancel_btn = QPushButton()
        self.cancel_btn.setFixedSize(16, 16)
        from ..utils import get_resource_path
        self.cancel_btn.setIcon(QIcon(get_resource_path("assets/icons/close.svg")))
        self.cancel_btn.setIconSize(QSize(12, 12))
        self.cancel_btn.setObjectName("cancelBtn")
        self.cancel_btn.setVisible(False)
        self.cancel_btn.clicked.connect(self.handle_cancel_click)
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        main_layout.addWidget(self.cancel_btn)

        self.delete_btn = QPushButton()
        self.delete_btn.setFixedSize(16, 16)
        self.delete_btn.setIcon(QIcon(get_resource_path('assets/icons/delete.svg')))
        self.delete_btn.setIconSize(QSize(12, 12))
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.setVisible(False)
        self.delete_btn.clicked.connect(self.handle_delete_click)
        self.delete_btn.setCursor(Qt.PointingHandCursor)
        main_layout.addWidget(self.delete_btn)

        self.status_btn = QPushButton()
        self.status_btn.setFixedSize(16, 16)
        self.status_btn.setIcon(self.get_status_icon())
        self.status_btn.setIconSize(QSize(12, 12))
        self.status_btn.setObjectName("statusBtn")
        self.status_btn.setCursor(Qt.ArrowCursor)
        main_layout.addWidget(self.status_btn)

        self.confirm_btn = QPushButton()
        self.confirm_btn.setFixedSize(16, 16)
        self.confirm_btn.setIcon(QIcon(get_resource_path('assets/icons/check.svg')))
        self.confirm_btn.setIconSize(QSize(12, 12))
        self.confirm_btn.setVisible(False)
        self.confirm_btn.setObjectName("confirmBtn")
        self.confirm_btn.clicked.connect(self.confirm_delete)
        self.confirm_btn.setCursor(Qt.PointingHandCursor)

        self.cancel_delete_btn = QPushButton()
        self.cancel_delete_btn.setFixedSize(16, 16)
        self.cancel_delete_btn.setIcon(QIcon(get_resource_path('assets/icons/close.svg')))
        self.cancel_delete_btn.setIconSize(QSize(12, 12))
        self.cancel_delete_btn.setVisible(False)
        self.cancel_delete_btn.setObjectName("cancelDeleteBtn")
        self.cancel_delete_btn.clicked.connect(self.cancel_delete)
        self.cancel_delete_btn.setCursor(Qt.PointingHandCursor)

        main_layout.addWidget(self.confirm_btn)
        main_layout.addWidget(self.cancel_delete_btn)

        self.apply_styles()
        self.update_buttons_visibility()

    def apply_styles(self):
        # 基础样式
        base_styles = """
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
            #statusBtn, #deleteBtn, #confirmBtn, #cancelDeleteBtn, #cancelBtn {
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
            #cancelBtn:hover {
                background-color: #f44336;
            }
            #confirmBtn:hover {
                background-color: #4caf50;
            }
            #cancelDeleteBtn:hover {
                background-color: #f44336;
            }
        """

        # 如果是系统任务，添加特殊样式
        if getattr(self.thread, 'is_system_task', False):
            system_styles = """
                TaskItemWidget {
                    background-color: #e3f2fd;
                    border-left: 3px solid #2196F3;
                }
                TaskItemWidget:hover {
                    background-color: #bbdefb;
                }
                #cmdLabel {
                    color: #1976D2;
                    font-weight: bold;
                }
            """
            self.setStyleSheet(base_styles + system_styles)
        else:
            self.setStyleSheet(base_styles)

    def truncate_command(self, cmd):
        """Truncate command text based on available width"""
        available_width = self.width() - 60
        avg_char_width = 6
        max_chars = max(8, available_width // avg_char_width)

        if len(cmd) <= max_chars:
            return cmd
        else:
            return cmd[:max_chars-3] + "..."

    def get_status_icon(self):
        """Get status icon based on task status"""
        color_map = {
            "_running": "#2196F3",
            "_finished": "#4CAF50",
            "_terminaled": "#FF9800",
            "_failed": "#F44336"
        }
        status = self.thread._status() if hasattr(self.thread, "_status") else "unknown"
        color = color_map.get(status, "#9E9E9E")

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
        super().resizeEvent(event)
        self.update_command_text()

    def update_command_text(self):
        """Update command text display"""
        # Use alias if available, otherwise use command
        display_text = getattr(self.thread, 'alias', None) or self.truncate_command(self.thread.command)
        self.cmd_label.setText(display_text)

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
            indicator_rect = QRect(0, 2, 4, self.height() - 4)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setBrush(QColor("#9C27B0"))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(indicator_rect, 2, 2)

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
        self.mouse_in_delete_area = True
        self.update_buttons_visibility()
        super().mouseMoveEvent(event)

    def update_buttons_visibility(self):
        """Update button visibility"""
        is_running = hasattr(self.thread, "_running") and self.thread._running
        is_system_task = getattr(self.thread, 'is_system_task', False)

        if is_system_task:
            # 系统任务：隐藏所有操作按钮，只显示状态按钮
            self.cancel_btn.setVisible(False)
            self.status_btn.setVisible(True)
            self.delete_btn.setVisible(False)
            self.confirm_btn.setVisible(False)
            self.cancel_delete_btn.setVisible(False)
        elif is_running:
            if self.is_hovered:
                self.cancel_btn.setVisible(True)
                self.status_btn.setVisible(False)
            else:
                self.cancel_btn.setVisible(False)
                self.status_btn.setVisible(True)
            self.delete_btn.setVisible(False)
            self.confirm_btn.setVisible(False)
            self.cancel_delete_btn.setVisible(False)
        elif self.confirming_delete:
            self.cancel_btn.setVisible(False)
            self.status_btn.setVisible(False)
            self.delete_btn.setVisible(False)
            self.confirm_btn.setVisible(True)
            self.cancel_delete_btn.setVisible(True)
        else:
            self.cancel_btn.setVisible(False)
            self.status_btn.setVisible(True)
            self.delete_btn.setVisible(self.is_hovered)
            self.confirm_btn.setVisible(False)
            self.cancel_delete_btn.setVisible(False)

    def mousePressEvent(self, event):
        self.clicked.emit(self)
        super().mousePressEvent(event)

    def handle_cancel_click(self):
        """Handle cancel button click"""
        self.terminate_callback(self)

    def handle_delete_click(self):
        """Handle delete button click"""
        self.confirming_delete = True
        self.update_buttons_visibility()

    def confirm_delete(self):
        """Confirm delete"""
        self.delete_callback(self)

    def cancel_delete(self):
        """Cancel delete"""
        if self.confirming_delete:
            self.confirming_delete = False
            self.update_buttons_visibility()

    def set_selected(self, selected):
        self.is_selected = selected
        self.update()

    def update_status(self):
        """Update status icon and button visibility"""
        self.status_btn.setIcon(self.get_status_icon())
        self.update_buttons_visibility()
        self.update()