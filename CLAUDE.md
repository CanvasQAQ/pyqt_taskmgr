# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Setup and Installation
```bash
# Install dependencies and create virtual environment
uv sync

# Run the application
uv run python main.py
```

### Development Workflow
1. Use `uv sync` for initial setup and dependency management
2. Edit Python files in the `shell_task_manager/` directory
3. Test changes by running `uv run python main.py`
4. No hot reload available - restart application to see changes

## Architecture Overview

This is a PyQt5-based shell task manager application that provides a GUI for executing and managing multiple shell commands concurrently with real-time output monitoring.

### Core Architecture Pattern
The application follows a **Model-View-Controller (MVC)** pattern with clear separation:

- **Model**: `core/` - Business logic and task management
- **View**: `ui/` and `widgets/` - User interface components
- **Controller**: `main_window.py` - Main application coordination

### Key Components

#### Entry Point
- `main.py` - Application entry point, creates QApplication and ShellTaskManager window

#### Core Logic (`core/`)
- `task_manager.py` - Central task management using Qt signals/slots for communication
- `command_worker.py` - Thread-based command execution using PTY for interactive shell commands

#### UI Components (`ui/`)
- `task_list.py` - Custom QListWidget for displaying and managing tasks
- `input_dialog.py` - Dialog for handling interactive input requirements

#### Custom Widgets (`widgets/`)
- `searchable_text_browser.py` - QTextBrowser with search functionality
- `memory_monitor.py` - Real-time memory usage monitoring
- `log_size_widget.py` - Log directory size monitoring
- `floating_info_label.py` - Floating info labels with timing metrics

#### Utilities (`utils/`)
- `ansi_utils.py` - ANSI to HTML conversion using C library (`lib/libansi_to_html.so`)
- `__init__.py` - Utility exports and resource path management

### Key Features
1. **Multi-task Management**: Execute multiple shell commands concurrently
2. **Real-time Output**: Live output streaming with ANSI color support
3. **Interactive Input**: Handle prompts and interactive command input
4. **Resource Monitoring**: Real-time memory usage and log size monitoring
5. **Task Persistence**: Automatic logging to `./test_log/` directory
6. **Searchable Output**: Text search within command outputs

### Technology Stack
- **Language**: Python 3.13+
- **GUI Framework**: PyQt5 5.15.11
- **Package Manager**: uv
- **Concurrency**: QThread with Qt signal/slot mechanism
- **Shell Integration**: PTY (pseudo-terminal) for interactive commands
- **Performance**: C library for ANSI parsing (`lib/libansi_to_html.so`)

### Dependencies
Core dependencies from `pyproject.toml`:
- `psutil>=7.0.0` - System monitoring
- `pyqt5` - GUI framework
- `rich>=14.1.0` - Rich text formatting

### File Structure
```
/home/canvas/pyqt_taskmgr/
├── main.py                          # Application entry point
├── shell_task_manager/
│   ├── __init__.py                 # Package initialization
│   ├── main_window.py             # Main application window
│   ├── core/
│   │   ├── task_manager.py        # Central task management
│   │   └── command_worker.py      # Thread-based command execution
│   ├── ui/
│   │   ├── task_list.py           # Task list widget
│   │   └── input_dialog.py        # Interactive input dialog
│   ├── widgets/
│   │   ├── searchable_text_browser.py    # Searchable text display
│   │   ├── memory_monitor.py             # Memory monitoring widget
│   │   ├── log_size_widget.py            # Log size widget
│   │   └── floating_info_label.py       # Floating info labels
│   └── utils/
│       ├── ansi_utils.py           # ANSI parsing utilities
│       └── __init__.py             # Utility exports
├── lib/
│   └── libansi_to_html.so          # C library for ANSI parsing
├── demo/                            # Demo and test files
├── test_log/                        # Task output logs (excluded from git)
├── .venv/                           # Virtual environment (excluded)
├── pyproject.toml                   # Project configuration
└── uv.lock                          # Dependency lock file
```

### Important Notes
- Uses PTY (pseudo-terminal) for full terminal emulation and interactive command support
- Qt signals/slots provide decoupled communication between components
- Log outputs are automatically saved to `./test_log/` directory
- Application requires Python 3.13+ due to specific dependency requirements
- The README.md contains outdated project structure information and mentions DeepSeek API integration which is not present in the current codebase

### Static Resource Management
All static resources (SVG icons, QSS stylesheets, images, etc.) must be referenced using the `get_resource_path` utility from `shell_task_manager.utils`:

```python
from ..utils import get_resource_path
# For icons
self.setIcon(QIcon(get_resource_path('assets/icons/memory.svg')))
# For stylesheets
with open(get_resource_path('assets/styles/material_scrollbar.qss'), 'r', encoding='utf-8') as f:
```

**Resource Path Convention:**
- Icons: `assets/icons/[filename].svg`
- Stylesheets: `assets/styles/[filename].qss`
- All paths should use single quotes for consistency

This ensures proper resource loading across different environments and deployment scenarios.

### Testing Conventions

#### Important Testing Rule
**Always use `uv run python` instead of system `python` for all testing and execution:**

```bash
# ✅ Correct - use uv run python
uv run python main.py
uv run python test_script.py

# ❌ Incorrect - never use system python
python main.py
python test_script.py
```

**Why this matters:**
- Ensures consistent Python environment and dependencies
- Uses the project's virtual environment managed by uv
- Prevents dependency version conflicts
- Guarantees reproducible test results across different systems

#### Testing Guidelines
1. **Application Testing**: Always run the main application with `uv run python main.py`
2. **Script Testing**: Use `uv run python script_name.py` for any test scripts
3. **One-off Commands**: Even for quick tests, always prefix with `uv run python`
4. **CI/CD**: Ensure all automated testing uses `uv run python` commands

**Examples:**
```bash
# Run main application
uv run python main.py

# Run individual test files
uv run python test_system_output.py
uv run python test_ansi_colors.py
uv run python test_crash_protection.py

# Run demo files
uv run python demo/some_demo_script.py
```

This convention ensures all testing happens in the correct environment with the right dependencies.

#### File Organization Conventions

**Test File Placement**
- All testing and demo files must be placed in the `demo/` directory
- Never create test files in the project root directory
- This keeps the project structure clean and organized

```
/home/canvas/pyqt_taskmgr/
├── demo/                            # All test and demo files here
│   ├── test_ansi_colors.py         # ANSI color testing
│   ├── test_crash_protection.py     # Crash protection testing
│   ├── test_main_crash.py          # Main crash testing
│   └── ...                         # Other test/demo files
├── main.py                          # Application entry point
├── shell_task_manager/               # Main source code
└── ...                              # Other project files
```

**File Naming Conventions**
- Test files should use descriptive names with `test_` prefix
- Demo files should clearly indicate their purpose
- Use underscores instead of spaces or hyphens in filenames

**Examples:**
```bash
# ✅ Correct - files in demo directory
demo/test_ansi_colors.py
demo/test_crash_protection.py
demo/test_system_output.py
demo/demo_usage_examples.py

# ❌ Incorrect - files in wrong location
test_ansi_colors.py                    # Should be in demo/
crash_test.py                         # Should be in demo/ with test_ prefix
```

This organization ensures:
- Clean project root directory
- Easy identification of test/demo files
- Proper separation between production code and testing code
- Consistent file management across the project