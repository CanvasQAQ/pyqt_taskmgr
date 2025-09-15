#!/usr/bin/env python3
"""
测试ANSI颜色处理功能
"""

import sys
sys.path.insert(0, '/home/canvas/pyqt_taskmgr')

from shell_task_manager.utils.ansi_utils import parse_ansi_only

def test_ansi_colors():
    """测试各种ANSI颜色代码"""

    # 测试用例
    test_cases = [
        # 基本颜色
        "\033[31m红色文本\033[0m",
        "\033[32m绿色文本\033[0m",
        "\033[33m黄色文本\033[0m",
        "\033[34m蓝色文本\033[0m",
        "\033[35m紫色文本\033[0m",
        "\033[36m青色文本\033[0m",

        # 样式组合
        "\033[1;31m粗体红色\033[0m",
        "\033[4;32m下划线绿色\033[0m",
        "\033[1;4;33m粗体下划线黄色\033[0m",

        # 背景颜色
        "\033[41m红色背景\033[0m",
        "\033[42m绿色背景\033[0m",
        "\033[44m蓝色背景\033[0m",

        # 复杂组合
        "\033[1;38;5;208;48;5;237m粗体橙色紫底\033[0m",
        "\033[3;4;38;5;21m斜体下划线蓝色\033[0m",

        # 带图标的测试
        "✅ \033[32;1m成功\033[0m: 操作完成",
        "⚠️ \033[33;1m警告\033[0m: 需要注意",
        "❌ \033[31;1m错误\033[0m: 发生故障",
        "ℹ️ \033[36;1m信息\033[0m: 系统状态",
    ]

    print("=== ANSI颜色代码测试 ===")
    print("测试parse_ansi_only函数的ANSI到HTML转换功能\n")

    for i, ansi_text in enumerate(test_cases, 1):
        print(f"测试 {i}:")
        print(f"  原文: {repr(ansi_text)}")

        try:
            html_result = parse_ansi_only(ansi_text)
            print(f"  HTML: {html_result}")
        except Exception as e:
            print(f"  错误: {e}")

        print()

if __name__ == "__main__":
    test_ansi_colors()