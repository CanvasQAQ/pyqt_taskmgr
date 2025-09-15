#!/usr/bin/env python3
"""
带真正超时功能的输入测试脚本
运行示例：python3 input_test.py
"""

import time
import sys
import select

class InputTester:
    """输入测试器类"""
    
    def __init__(self):
        self.test_count = 0
    
    def print_header(self, title):
        """打印测试标题"""
        print(f"\n{'='*50}")
        print(f"测试 {self.test_count}: {title}")
        print(f"{'='*50}")
        self.test_count += 1
    
    def input_with_timeout(self, prompt, timeout=5, default=None):
        """带超时和默认值的输入函数"""
        print(f"\n{prompt}")
        print(f"⏰ 超时: {timeout}秒 | 默认值: {default if default is not None else '无'}")
        
        # 使用 select 实现超时输入
        rlist, _, _ = select.select([sys.stdin], [], [], timeout)
        
        if rlist:
            return sys.stdin.readline().strip()
        else:
            print("⏰ 超时！")
            return default
    
    def simple_input_test(self):
        """基础输入功能测试"""
        self.print_header("基础测试")

        
        name = input("👤 请输入你的名字: ")
        print(f"✅ 你好, {name}!")
        
        choice = input("➡️  请输入选择 (y/n): ")
        if choice.lower() == 'y':
            print("🚀 继续执行...")
            return True
        print("👋 退出执行")
        return False
    
    def timeout_input_test(self):
        """超时输入功能测试"""
        self.print_header("超时测试")
        
        test_cases = [
            ("请在5秒内输入内容", 5, None),
            ("请在3秒内输入 'hello'", 3, None),
            ("请在2秒内输入回应", 2, None)
        ]
        
        for prompt, timeout, default in test_cases:
            response = self.input_with_timeout(prompt, timeout, default)
            if response is not None:
                print(f"📝 你: '{response}'")
            else:
                print("⏭️  跳过")
            print()
    
    def timeout_with_default_test(self):
        """带默认值的超时输入测试"""
        self.print_header("带默认值的超时")
        
        response = self.input_with_timeout(
            "请在10秒内输入数字", 
            10, 
            "42"
        )
        
        if response and response.isdigit():
            print(f"🔢 你的数字: {response}")
        else:
            print(f"🔢 使用默认值: {response}")
    
    def multiple_inputs_test(self):
        """多轮超时输入测试"""
        self.print_header("多轮测试")
        
        test_scenarios = [
            ("第一轮输入 (4秒)", 4, "超时1"),
            ("第二轮输入 (3秒)", 3, "超时2"), 
            ("第三轮输入 (2秒)", 2, "超时3")
        ]
        
        results = []
        for prompt, timeout, default in test_scenarios:
            response = self.input_with_timeout(prompt, timeout, default)
            results.append(response)
            time.sleep(0.5)
        
        print("\n📊 结果汇总:")
        for i, result in enumerate(results, 1):
            print(f"  {i}: '{result}'")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("🎯 功能测试脚本启动")
        print("💡 提示: 请在提示时进行")
        
        try:
            if not self.simple_input_test():
                return
            
            self.timeout_input_test()
            self.timeout_with_default_test()
            self.multiple_inputs_test()
            
        except KeyboardInterrupt:
            print("\n\n🛑 测试被用户中断")
        except Exception as e:
            print(f"\n❌ 测试出错: {e}")
        
        print("\n🎉 所有测试完成！")

if __name__ == "__main__":
    tester = InputTester()
    tester.run_all_tests()
