# pyqt taskmgr

A Python application for testing DeepSeek API integration with Claude Code functionality.

## Features

- DeepSeek API integration
- Task management system
- GUI interface using PyQt5
- Memory and performance monitoring
- Rich console output with ANSI formatting

## Requirements

- Python 3.13+
- PyQt5 (GUI framework)
- uv (Python package manager)
- psutil (system monitoring)
- rich (rich text formatting)

## Installation

```bash
uv sync
```

## Usage

Run the main application:

```bash
uv run python main.py
```

## Project Structure

```
deepseek_api_cc_test/
├── src/
│   ├── core/           # Core application logic
│   │   ├── main.py     # Main application entry
│   │   └── task_manager.py
│   ├── ui/             # User interface components
│   │   ├── tasklist_ui.py
│   │   └── tasklist_ui_backup.py
│   └── utils/          # Utility functions
│       ├── ansi_utils.py
│       ├── floating_info_test.py
│       ├── input_test.py
│       ├── log_size_sum.py
│       ├── mem_check.py
│       ├── memcheck_backup.py
│       └── textsearch.py
├── assets/             # Static assets
├── demo/               # Demo files
├── test/               # Test files
├── pyproject.toml      # Project configuration
├── uv.lock            # Dependency lock file
└── README.md          # This file
```

## Development

This project uses `uv` for dependency management and package building. The main entry point is `src/core/main.py`.

## License

MIT License