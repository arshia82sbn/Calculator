# 🧮 Modern CTk Calculator

A professionally refactored, robust, and secure calculator built with `CustomTkinter` and `SQLite`.

## ✨ Features

- **Modern UI**: Clean, responsive layout using `CustomTkinter` grid system.
- **Safe Evaluation**: AST-based expression parser (no `eval()` usage).
- **Persistent History**: SQLite database with context managers and parameterized queries.
- **Keyboard Support**: Full binding for digits, operators, Enter, Backspace, and Escape.
- **CSV Export**: Export your calculation history to CSV.
- **Robust Error Handling**: Graceful handling of invalid expressions and division by zero.
- **Clean Architecture**: Clear separation of concerns between UI, Logic, and Persistence layers.

## 📂 Project Structure

```
/repo-root
├─ assets/              # Static assets (logo, etc.)
├─ docs/                # Documentation
├─ scripts/             # Utility scripts (run_local.sh)
├─ src/
│  └─ calculator_app/
│     ├─ __init__.py
│     ├─ main.py         # Entrypoint
│     ├─ ui.py           # UI Layer (CustomTkinter)
│     ├─ evaluator.py    # Logic Layer (Safe AST parser)
│     ├─ persistence.py  # Data Layer (SQLite)
│     ├─ config.py       # Configuration & Constants
│     └─ utils.py        # Helpers
├─ tests/               # Unit tests
├─ pyproject.toml       # Project metadata & dependencies
└─ README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.9+

### Installation

1. Clone the repository.
2. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install the package in editable mode with development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

### Running the App

You can run the app using the provided script:
```bash
./scripts/run_local.sh
```
Or directly via python:
```bash
python -m src.calculator_app.main
```

## 🧪 Testing & Quality

### Running Tests
```bash
pytest
```

### Linting & Formatting
```bash
ruff check .
black .
```

## 🧠 Design Decisions

- **Percentage (`%`)**: Implemented as a unary operator that divides the preceding number by 100 (e.g., `10%` becomes `0.1`).
- **Arithmetic**: Uses standard Python float arithmetic. `Decimal` was considered but float is standard for general-purpose calculators.
- **Safe Evaluation**: Used Python's `ast` module to parse expressions into a tree and evaluate only supported nodes (BinOp, UnaryOp, Constant). This completely avoids the security risks of `eval()`.
- **UI Layout**: Migrated from absolute `.place()` positioning to a flexible `.grid()` system for better maintainability and responsiveness.

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
