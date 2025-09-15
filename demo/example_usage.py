#!/usr/bin/env python3
"""
示例用法：如何调用封装后的Shell管理器模块
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.core.shell_manager import ShellTaskManager, create_shell_manager, run_shell_manager

def demo_direct_usage():
    """直接使用ShellTaskManager类"""
    print("=== 直接使用ShellTaskManager类 ===")

    # 创建应用和窗口
    app, window = create_shell_manager()

    # 可以在这里进行自定义设置
    window.setWindowTitle("自定义标题 - Shell Task Manager")
    window.resize(1200, 700)

    # 显示窗口
    window.show()

    # 运行应用
    return app.exec_()

def demo_simple_usage():
    """简单使用方式"""
    print("=== 简单使用方式 ===")

    # 直接运行管理器
    return run_shell_manager()

def demo_custom_commands():
    """自定义预填充命令示例"""
    print("=== 自定义预填充命令 ===")

    app, window = create_shell_manager()

    # 自定义预填充命令
    window.prefill_commands.update({
        "hello_world": "echo 'Hello World!'",
        "list_files": "ls -la",
        "python_version": "python --version",
        "custom_script": "python3 /path/to/your/script.py"
    })

    # 清空现有的预填充按钮并重新创建
    for i in reversed(range(window.layout().itemAt(0).count())):
        widget = window.layout().itemAt(0).itemAt(i).widget()
        if widget:
            widget.deleteLater()

    # 重新创建预填充按钮
    prefill_layout = window.layout().itemAt(0)
    for name in window.prefill_commands:
        button = QPushButton(name)
        prefill_layout.addWidget(button)
        button.clicked.connect(window.handle_prefill_click)

    window.show()
    return app.exec_()

if __name__ == "__main__":
    # 使用方法1: 直接运行
    # sys.exit(demo_simple_usage())

    # 使用方法2: 自定义使用
    # sys.exit(demo_direct_usage())

    # 使用方法3: 自定义命令
    # sys.exit(demo_custom_commands())

    # 默认使用简单方式
    sys.exit(demo_simple_usage())