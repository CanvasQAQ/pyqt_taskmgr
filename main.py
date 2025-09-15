#!/usr/bin/env python3
"""
Shell Task Manager - Main application entry point
"""

import sys
import time
import logging
import threading
import traceback
from shell_task_manager import ShellTaskManager

def restore_console_output():
    """Restore console output functionality"""
    try:
        # Try to re-enable standard output
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__

        # Reconfigure basic logging
        root_logger = logging.getLogger()
        root_logger.handlers.clear()
        handler = logging.StreamHandler(sys.__stderr__)
        formatter = logging.Formatter('[%(levelname)s] %(name)s: %(message)s')
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)
        root_logger.setLevel(logging.INFO)

    except Exception:
        # If recovery fails, at least ensure we can print error messages
        pass

def handle_emergency_error(error):
    """Handle emergency error situation"""
    # Restore console output
    restore_console_output()

    # Print prominent error title
    print("\n" + "="*80)
    print("🔥 Shell Task Manager Crash Report 🔥")
    print("="*80)
    print()

    # Print error type and message
    print(f"❌ Error Type: {type(error).__name__}")
    print(f"💬 Error Message: {str(error)}")
    print()

    # Print complete stack trace
    print("📋 Complete Stack Trace:")
    print("-"*80)
    traceback.print_exc()
    print("-"*80)
    print()

    # Print recovery suggestions
    print("🔧 Recommended Actions:")
    print("   1. Check specific issues in the error information above")
    print("   2. If dependency issue, run: uv sync")
    print("   3. If permission issue, check file access permissions")
    print("   4. Restart application to resolve temporary issues")
    print("   5. If problem persists, report this error information")
    print()
    print("="*80)

def setup_emergency_error_handling():
    """Setup emergency error handling"""

    def emergency_exception_hook(exc_type, exc_value, exc_traceback):
        """Global uncaught exception handling hook"""
        restore_console_output()

        print("\n" + "="*80)
        print("🚨 Unhandled Exception Captured 🚨")
        print("="*80)
        print()

        print(f"❌ Exception Type: {exc_type.__name__}")
        print(f"💬 Exception Message: {str(exc_value)}")
        print()

        print("📋 Stack Trace:")
        print("-"*80)
        traceback.print_exception(exc_type, exc_value, exc_traceback)
        print("-"*80)
        print()

        print("="*80)

        # Ensure program exits
        sys.exit(1)

    # Set global exception hook
    sys.excepthook = emergency_exception_hook

def test_output_messages():
    """Periodically output test messages with ANSI color codes"""
    messages = [
        ("System startup completed", "\033[32m"),  # Green
        ("Initializing components...", "\033[33m"),  # Yellow
        ("Test INFO level log message", "\033[36m"),  # Cyan
        ("Test WARNING level log message", "\033[35m"),  # Magenta
        ("Test ERROR level log message", "\033[31m"),  # Red
        ("Application running normally", "\033[32m"),  # Green
        ("Memory usage monitoring...", "\033[34m"),  # Blue
        ("Log file size monitoring...", "\033[35m"),  # Magenta
    ]

    ansi_tests = [
        # Basic color tests
        ("\033[31mRed Text\033[0m"),
        ("\033[32mGreen Text\033[0m"),
        ("\033[33mYellow Text\033[0m"),
        ("\033[34mBlue Text\033[0m"),
        ("\033[35mMagenta Text\033[0m"),
        ("\033[36mCyan Text\033[0m"),
        ("\033[37mWhite Text\033[0m"),

        # Background color tests
        ("\033[41mRed Background\033[0m"),
        ("\033[42mGreen Background\033[0m"),
        ("\033[44mBlue Background\033[0m"),

        # Style tests
        ("\033[1mBold Text\033[0m"),
        ("\033[3mItalic Text\033[0m"),
        ("\033[4mUnderline Text\033[0m"),
        ("\033[5mBlink Text\033[0m"),
        ("\033[7mReverse Text\033[0m"),

        # Combination style tests
        ("\033[1;31mBold Red\033[0m"),
        ("\033[4;32mUnderline Green\033[0m"),
        ("\033[1;4;33mBold Underline Yellow\033[0m"),

        # 256 color tests
        ("\033[38;5;196m256 Red\033[0m"),
        ("\033[38;5;46m256 Cyan\033[0m"),
        ("\033[38;5;226m256 Yellow\033[0m"),

        # Complex combination tests
        ("=== Complex Style Tests ==="),
        ("\033[1;38;5;208;48;5;237mBold Orange Purple Background\033[0m"),
        ("\033[3;4;38;5;21mItalic Underline Blue\033[0m"),
        ("\033[1;3;4;31;47mBold Italic Underline Red White Background\033[0m"),

        # Special effect tests
        ("✅ \033[32;1mSuccess\033[0m: Operation completed"),
        ("⚠️ \033[33;1mWarning\033[0m: Attention required"),
        ("❌ \033[31;1mError\033[0m: Failure occurred"),
        ("ℹ️ \033[36;1mInfo\033[0m: System status"),
        ("🔥 \033[91;1mHighlight Red\033[0m: Serious error"),
        ("💎 \033[94;1mHighlight Blue\033[0m: Important info"),
    ]

    for i, (message, color_code) in enumerate(messages):
        # Output message using ANSI color codes
        colored_message = f"{color_code}[Test Message {i+1}] {message}\033[0m"
        print(colored_message)
        logging.info(f"[Logging Test {i+1}] {message}")

        if i == 3:
            # Error messages also use red
            error_message = "\033[31;1mError test message - this is a serious error\033[0m"
            print(error_message, file=sys.stderr)

        if i == 5:
            # Insert some specific ANSI tests in the middle
            print("\n=== ANSI Color Code Test Start ===")
            for j, ansi_text in enumerate(ansi_tests):
                print(f"ANSI Test {j+1}: {ansi_text}")
                time.sleep(0.5)  # Brief delay for observation
            print("=== ANSI Color Code Test End ===\n")

        time.sleep(2)

def main():
    """Main application entry point"""
    try:
        # Setup emergency error handling
        setup_emergency_error_handling()

        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtCore import QTimer

        app = QApplication(sys.argv)
        window = ShellTaskManager()
        window.show()

        # Wait for UI to fully initialize before starting test
        def start_test():
            print("=== System Output Redirection Test Start ===")
            logging.info("=== System Output Redirection Test Start ===")

            # Run test output in background thread
            test_thread = threading.Thread(target=test_output_messages, daemon=True)
            test_thread.start()

        # Start test after 3 seconds delay
        QTimer.singleShot(3000, start_test)

        sys.exit(app.exec_())

    except KeyboardInterrupt:
        # Handle user pressing Ctrl+C
        restore_console_output()
        print("\n👋 User interrupted program execution")
        sys.exit(0)

    except Exception as e:
        # Catch all other exceptions
        handle_emergency_error(e)
        sys.exit(1)

if __name__ == "__main__":
    main()