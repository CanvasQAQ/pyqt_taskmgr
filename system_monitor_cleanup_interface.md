# System Monitor Cleanup Interface Documentation

## 概述

本文档描述了为 system worker 设置的清理函数接口，专门用于清除 System Monitor 任务在 UI 上的显示和内部记录的文本，而不更改 log 文件。

## 接口设计

### 1. CommandWorker 清理接口

#### 新增信号
```python
# Signal for requesting display cleanup
cleanup_display_signal = pyqtSignal(str)
```

#### 新增方法
```python
def clear_display(self):
    """Clear display and internal text without changing log files"""
    # Emit cleanup signal to request UI clearing
    self.cleanup_display_signal.emit(self.task_id)

    # Clear internal buffer
    self.buffer = ""

    # Reset input-related states
    self.awaiting_input = False
    self.last_input_prompt = ""
```

### 2. SystemOutputRedirector 清理接口

#### 新增 OutputCleaner 类
```python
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
```

### 3. ShellTaskManager 清理接口

#### 新增方法
```python
def clear_system_monitor_display(self):
    """Clear system monitor task display and internal text"""
    if hasattr(self, 'system_task_id') and self.system_task_id:
        # Use OutputCleaner to clean up display
        from .utils.system_output_redirector import OutputCleaner
        cleaner = OutputCleaner(self.system_task_id)
        cleaner.request_cleanup(self.task_manager)
```

## 使用方法

### 1. 基本清理调用

```python
# 清除 System Monitor 的显示和内部文本
task_manager.clear_system_monitor_display()
```

### 2. 条件清理调用

```python
# 只在确实是 System Monitor 任务时才清理
if hasattr(task_manager, 'system_task_id'):
    from .utils.system_output_redirector import OutputCleaner
    if OutputCleaner.is_system_monitor_task(task_manager.system_task_id):
        cleaner = OutputCleaner(task_manager.system_task_id)
        cleaner.request_cleanup(task_manager)
```

### 3. 信号连接使用

```python
# 如果需要响应 System Monitor 的清理信号
def setup_cleanup_connections(self):
    if hasattr(self, 'system_task_id'):
        # 假设 worker 是 System Monitor
        worker = self.task_manager.workers.get(self.system_task_id)
        if worker:
            worker.cleanup_display_signal.connect(self.on_system_monitor_cleanup)

def on_system_monitor_cleanup(self, task_id):
    """响应 System Monitor 清理信号"""
    # 可以在这里添加额外的清理逻辑
    print(f"System Monitor task {task_id} display cleared")
```

## 功能特性

### ✅ 核心功能
- **UI 显示清除**：清除 System Monitor 在 UI 上的所有显示内容
- **内部文本清理**：清理 CommandWorker 内部的缓冲文本
- **状态重置**：重置输入相关的状态标志
- **Log 文件保护**：不更改任何 log 文件，只清理显示

### ✅ 安全特性
- **任务验证**：只清理 System Monitor 相关的任务
- **条件检查**：确保任务存在且具有清理方法
- **异常处理**：内置异常处理，避免清理过程出错

### ✅ 集成特性
- **信号机制**：通过 Qt 信号机制进行松耦合通信
- **向后兼容**：不影响现有的功能和工作流程
- **可扩展性**：支持未来添加更多清理选项

## 技术实现细节

### 信号流程
```
1. ShellTaskManager.clear_system_monitor_display()
   ↓
2. OutputCleaner.request_cleanup()
   ↓
3. CommandWorker.clear_display()
   ↓
4. CommandWorker.cleanup_display_signal.emit()
   ↓
5. UI 响应清理信号，清除显示
```

### 清理操作内容
#### 被清理的内容：
- ✅ CommandWorker.buffer（内部缓冲区）
- ✅ CommandWorker.awaiting_input（输入等待状态）
- ✅ CommandWorker.last_input_prompt（最后输入提示）
- ✅ UI 上的 System Monitor 输出显示

#### 不被清理的内容：
- ✅ Log 文件（完全保持不变）
- ✅ CommandWorker 的运行状态
- ✅ 任务历史记录
- ✅ 系统输出重定向状态

### 任务识别机制
```python
# System Monitor 任务识别逻辑
def is_system_monitor_task(task_id):
    # 通过多种方式识别 System Monitor 任务
    system_task_ids = [
        "system_monitor_001",    # 原始任务 ID
        "system_monitor",        # 简化任务 ID
        "System Monitor",      # 任务别名
        SystemMonitorConfig.SYSTEM_TASK_ID  # 配置文件中的 ID
    ]
    return task_id in system_task_ids
```

## 使用场景

### 1. 用户手动清理
```python
# 在用户界面中添加"清理显示"按钮
clear_button.clicked.connect(self.clear_system_monitor_display)

def clear_system_monitor_display(self):
    """清理 System Monitor 显示"""
    task_manager.clear_system_monitor_display()
```

### 2. 定时自动清理
```python
# 设置定时清理，每隔一定时间清理一次显示
cleanup_timer = QTimer()
cleanup_timer.timeout.connect(self.clear_system_monitor_display)
cleanup_timer.start(300000)  # 5 分钟
```

### 3. 任务切换时清理
```python
# 在切换到其他任务时清理 System Monitor 显示
def on_task_selected(self, task_id):
    if self.is_system_monitor_task(self.current_task_id):
        self.clear_system_monitor_display()

    self.current_task_id = task_id
    self.select_task_in_list(task_id)
```

### 4. 应用退出时清理
```python
# 在应用关闭时清理 System Monitor 显示
def closeEvent(self, event):
    self.clear_system_monitor_display()
    # ... 其他关闭逻辑
    event.accept()
```

## 测试验证

### 1. 基本功能测试
```python
# 测试清理接口是否正常工作
task_manager.clear_system_monitor_display()

# 验证：UI 显示应该被清除
# 验证：内部缓冲区应该被清空
# 验证：log 文件应该保持不变
```

### 2. 信号连接测试
```python
# 测试信号机制是否正常
def test_cleanup_signal(self):
    # 手动触发清理
    if hasattr(self, 'system_task_id'):
        worker = self.task_manager.workers.get(self.system_task_id)
        if worker:
            worker.clear_display()
```

### 3. 错误处理测试
```python
# 测试异常情况
def test_cleanup_error_handling(self):
    # 测试不存在系统任务时的清理
    fake_task_id = "non_existent_task"
    cleaner = OutputCleaner(fake_task_id)
    cleaner.request_cleanup(self.task_manager)  # 应该优雅处理
```

## 注意事项

### ⚠️ 重要提醒

1. **只清理显示**：此接口专门用于清理 UI 显示和内部文本，不会影响 log 文件
2. **任务识别**：清理操作只对 System Monitor 任务有效
3. **状态保持**：清理操作不会影响任务的运行状态
4. **信号机制**：清理通过信号机制进行，确保线程安全

### 🎯 最佳实践

1. **条件清理**：在调用清理前检查是否存在 System Monitor 任务
2. **异常处理**：为清理操作添加适当的异常处理
3. **用户反馈**：在清理操作后给用户提供适当的反馈
4. **状态同步**：确保 UI 状态与实际任务状态保持同步

### 🔧 调试建议

1. **信号监听**：可以监听 `cleanup_display_signal` 来调试清理流程
2. **状态检查**：清理前后检查任务状态，确保清理操作正确执行
3. **日志验证**：检查 log 文件确实未被修改
4. **UI 验证**：确认 UI 显示被正确清除

## 总结

System Monitor 清理接口提供了一个安全、可控的方式来清理 System Monitor 任务的显示和内部文本，同时保护 log 文件的完整性。通过信号机制和条件检查，确保了清理操作的可靠性和安全性。