# 缺失的SVG图标列表

## 代码中引用但项目中不存在的SVG图标

### 需要补充的SVG图标文件

| 图标文件名 | 使用位置 | 功能描述 |
|---------|---------|---------|
| `copy.svg` | log_size_widget.py - 复制提示内容 | 复制功能图标 |
| `recycle.svg` | memory_monitor.py - 垃圾回收 | 垃圾回收/清理功能图标 |
| `send.svg` | input_dialog.py - 发送输入 | 发送/提交功能图标 |
| `trash.svg` | log_size_widget.py - 清空日志 | 清空/删除功能图标 |
| `app.svg` | main_window.py, main_refactored.py - 应用程序图标 | 主应用程序图标 |

### 图标功能详细说明

#### 1. `copy.svg` - 复制图标
- **使用位置**：`shell_task_manager/widgets/log_size_widget.py`
- **功能**：复制提示内容到剪贴板
- **预期样式**：简洁的复制图标，建议使用蓝色或灰色
- **使用场景**：右键菜单中的"Copy Prompt Content"选项

#### 2. `recycle.svg` - 回收图标
- **使用位置**：`shell_task_manager/widgets/memory_monitor.py`
- **功能**：强制垃圾回收，释放未使用内存
- **预期样式**：循环/回收图标，建议使用绿色或蓝色
- **使用场景**：右键菜单中的"Force Garbage Collection"选项

#### 3. `send.svg` - 发送图标
- **使用位置**：`shell_task_manager/ui/input_dialog.py`
- **功能**：向任务发送输入内容
- **预期样式**：发送/箭头图标，建议使用蓝色或绿色
- **使用场景**：右键菜单中的"Send Input"菜单项

#### 4. `trash.svg` - 删除图标
- **使用位置**：`shell_task_manager/widgets/log_size_widget.py`、`memory_monitor.py`、`main_refactored.py`
- **功能**：删除/清空功能
- **预期样式**：垃圾桶/删除图标，建议使用红色或灰色
- **使用场景**：
  - log_size_widget.py: "Clear Logs"
  - memory_monitor.py: "Free Unused Memory"
  - main_refactored.py: "Clear finished tasks"

#### 5. `app.svg` - 应用图标
- **使用位置**：`shell_task_manager/main_window.py`、`main_refactored.py`
- **功能**：应用程序窗口图标
- **预期样式**：代表应用功能的主图标，建议使用终端/命令行相关的图标
- **使用场景**：应用程序窗口左上角图标，系统任务栏图标

### 推荐的图标设计风格

为了保持Material Design 3的设计一致性，建议：

1. **图标尺寸**：24x24px 或 32x32px
2. **线条粗细**：2-3px
3. **颜色方案**：
   - 主要功能：蓝色 (#2196F3)
   - 警告/删除：红色 (#F44336)
   - 成功/发送：绿色 (#4CAF50)
   - 中性/工具：灰色 (#757575)
4. **设计原则**：
   - 简洁明了，易于识别
   - 保持视觉一致性
   - 支持深色和浅色主题

### 添加方法

将上述SVG图标文件添加到以下目录：
```
/home/canvas/pyqt_taskmgr/shell_task_manager/assets/icons/
```

文件结构应该与现有图标保持一致，确保：
- 文件名为小写
- 使用`.svg`扩展名
- 保持适当的文件权限

### 验证步骤

添加图标后，可以通过以下方式验证：

1. **语法检查**：`uv run python -m py_compile [文件名].py`
2. **功能测试**：运行应用程序测试图标显示
3. **资源路径检查**：确保图标正确加载

### 优先级

按照使用频率和重要性排序：
1. **高优先级**：`app.svg`（应用程序图标）
2. **中优先级**：`trash.svg`、`send.svg`（常用功能）
3. **低优先级**：`copy.svg`、`recycle.svg`（辅助功能）

添加这些图标将完善项目的视觉效果和用户体验。