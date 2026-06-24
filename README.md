# Scientific Calculator

A professional, highly accurate scientific calculator desktop application.

## Features

* Basic Calculations (Addition, Subtraction, Multiplication, Division)
* Scientific Functions (Trigonometry, Logarithms, Exponents, Roots)
* Calculation History Tracking (local JSON storage)
* Modern Dark Mode Interface
* Safe Expression Evaluation

## Tech Stack

* **Frontend:** PyQt6
* **Backend:** Python 3
* **Testing:** pytest

## Installation Guide

1. Clone Repository (or download source code)
2. Create virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1  # On Windows PowerShell
   ```
3. Install Dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run Application:
   ```bash
   python src/main.py
   ```

## Folder Structure

```
scientific-calculator/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py
│   ├── ui/
│   │   └── calculator_window.py
│   ├── core/
│   │   └── engine.py
│   └── utils/
│       └── history_manager.py
└── tests/
    └── test_engine.py
```

## Future Improvements

* Add graphing capabilities
* Packaging into a standalone `.exe` using PyInstaller
* Add keyboard shortcuts mapping

## License

MIT
