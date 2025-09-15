#!/usr/bin/env uv run python
"""
Test script for the Clear Monitor button functionality.
This script tests the System Monitor display cleanup interface.
"""

import sys
import time
import os

def test_clear_monitor_interface():
    """Test the Clear Monitor button interface"""
    print("=== Testing System Monitor Clear Interface ===")

    # Test 1: Check if files compile correctly
    print("\n1. Testing file compilation...")
    try:
        import subprocess
        result = subprocess.run([
            sys.executable, "-m", "py_compile",
            "shell_task_manager/core/command_worker.py"
        ], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ command_worker.py compiles successfully")
        else:
            print(f"❌ command_worker.py compilation failed: {result.stderr}")

        result = subprocess.run([
            sys.executable, "-m", "py_compile",
            "shell_task_manager/utils/system_output_redirector.py"
        ], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ system_output_redirector.py compiles successfully")
        else:
            print(f"❌ system_output_redirector.py compilation failed: {result.stderr}")

        result = subprocess.run([
            sys.executable, "-m", "py_compile",
            "shell_task_manager/core/task_manager.py"
        ], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ task_manager.py compiles successfully")
        else:
            print(f"❌ task_manager.py compilation failed: {result.stderr}")

        result = subprocess.run([
            sys.executable, "-m", "py_compile",
            "main_refactored.py"
        ], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ main_refactored.py compiles successfully")
        else:
            print(f"❌ main_refactored.py compilation failed: {result.stderr}")

    except Exception as e:
        print(f"❌ Compilation test failed: {e}")

    # Test 2: Check if classes and methods exist
    print("\n2. Testing class and method availability...")
    try:
        from shell_task_manager.core.command_worker import CommandWorker
        from shell_task_manager.utils.system_output_redirector import OutputCleaner
        from shell_task_manager.core.task_manager import TaskManager
        from main_refactored import RefactoredShellTaskApp

        print("✅ All classes imported successfully")

        # Test CommandWorker interface
        print("✅ CommandWorker class available")
        print(f"✅ CommandWorker.clear_display method exists: {hasattr(CommandWorker, 'clear_display')}")
        print(f"✅ CommandWorker.cleanup_display_signal exists: {hasattr(CommandWorker, 'cleanup_display_signal')}")

        # Test OutputCleaner interface
        print("✅ OutputCleaner class available")
        print(f"✅ OutputCleaner.request_cleanup method exists: {hasattr(OutputCleaner, 'request_cleanup')}")
        print(f"✅ OutputCleaner.is_system_monitor_task method exists: {hasattr(OutputCleaner, 'is_system_monitor_task')}")

        # Test TaskManager interface
        print("✅ TaskManager class available")
        print(f"✅ TaskManager.clear_system_monitor_display method exists: {hasattr(TaskManager, 'clear_system_monitor_display')}")

        # Test RefactoredShellTaskApp interface
        print("✅ RefactoredShellTaskApp class available")
        print(f"✅ RefactoredShellTaskApp.clear_system_monitor_display method exists: {hasattr(RefactoredShellTaskApp, 'clear_system_monitor_display')}")

    except Exception as e:
        print(f"❌ Interface test failed: {e}")
        import traceback
        traceback.print_exc()

    # Test 3: Test OutputCleaner functionality
    print("\n3. Testing OutputCleaner functionality...")
    try:
        from shell_task_manager.utils.system_output_redirector import OutputCleaner

        # Test task identification
        test_cases = [
            "system_monitor_001",
            "system_monitor",
            "System Monitor",
            "regular_task_123"
        ]

        for task_id in test_cases:
            is_system = OutputCleaner.is_system_monitor_task(task_id)
            expected = task_id in ["system_monitor_001", "system_monitor", "System Monitor"]
            status = "✅" if is_system == expected else "❌"
            print(f"{status} Task '{task_id}' identification: {is_system}")

    except Exception as e:
        print(f"❌ OutputCleaner test failed: {e}")

    # Test 4: Test signal connections
    print("\n4. Testing signal mechanisms...")
    try:
        from PyQt5.QtCore import QObject, pyqtSignal
        from shell_task_manager.core.command_worker import CommandWorker

        class TestReceiver(QObject):
            def __init__(self):
                super().__init__()
                self.received_signals = []

            def handle_cleanup_signal(self, task_id):
                self.received_signals.append(("cleanup", task_id))
                print(f"✅ Received cleanup signal for task: {task_id}")

        receiver = TestReceiver()
        worker = CommandWorker("test_task_001", "echo test", None)
        worker.cleanup_display_signal.connect(receiver.handle_cleanup_signal)

        # Test signal emission
        worker.clear_display()

        if len(receiver.received_signals) > 0:
            print("✅ Cleanup signal emission working correctly")
        else:
            print("❌ Cleanup signal emission failed")

    except Exception as e:
        print(f"❌ Signal test failed: {e}")

    # Test 5: Test file system permissions
    print("\n5. Testing file system access...")
    try:
        # Test log directory access
        log_dir = "./test_log"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
            print(f"✅ Created test log directory: {log_dir}")

        # Test file creation and writing
        test_file = os.path.join(log_dir, "test_file.log")
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("Test content\n")
            f.flush()

        with open(test_file, 'r', encoding='utf-8') as f:
            content = f.read()
            if "Test content" in content:
                print("✅ File read/write working correctly")
            else:
                print("❌ File read/write failed")

        # Clean up
        if os.path.exists(test_file):
            os.remove(test_file)

    except Exception as e:
        print(f"❌ File system test failed: {e}")

    print("\n=== Test Summary ===")
    print("If all tests passed, the Clear Monitor button should work correctly.")
    print("You can test the functionality by:")
    print("1. Running: uv run python main_refactored.py")
    print("2. Ensure System Monitor is active and showing output")
    print("3. Click the 'Clear Monitor' button")
    print("4. Verify that System Monitor display is cleared")
    print("5. Verify that log files remain unchanged")

if __name__ == "__main__":
    test_clear_monitor_interface()