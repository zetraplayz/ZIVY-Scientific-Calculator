import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLineEdit, QPushButton, QListWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from core.engine import CalculatorEngine
from utils.history_manager import HistoryManager


class CalculatorWindow(QMainWindow):
    """Main calculator window — connects frontend UI to backend engine and history."""

    # Font sizes for display auto-scaling
    _DISPLAY_FONT_LARGE  = 40
    _DISPLAY_FONT_MEDIUM = 28
    _DISPLAY_FONT_SMALL  = 20

    def __init__(self):
        super().__init__()
        self.engine      = CalculatorEngine()
        self.history_mgr = HistoryManager()
        self.current_expression = ""

        self.setWindowTitle("ZIVY Scientific Calculator")
        
        import sys
        if getattr(sys, 'frozen', False):
            base_dir = sys._MEIPASS
        else:
            base_dir = os.path.dirname(__file__)
            
        icon_path = os.path.join(base_dir, "Zetra_Group_Logo.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
            
        self.setFixedSize(830, 620)
        self._setup_ui()
        self._apply_dark_theme()

    # ─────────────────────────────── UI SETUP ────────────────────────────────

    def _setup_ui(self):
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(24)

        main_layout.addWidget(self._build_calc_panel(), stretch=2)
        main_layout.addWidget(self._build_history_panel(), stretch=1)

        self.setCentralWidget(central_widget)
        self._refresh_history()

    def _build_calc_panel(self) -> QFrame:
        """Build the calculator keypad panel."""
        frame = QFrame()
        frame.setObjectName("calcFrame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        # ── Display ──
        self.display = QLineEdit()
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setMinimumHeight(90)
        self.display.setPlaceholderText("0")
        self.display.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        layout.addWidget(self.display)

        # ── Mode label (Degree) ──
        mode_label = QLabel("DEG")
        mode_label.setObjectName("modeLabel")
        mode_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(mode_label)

        # ── Button grid ──
        #  Layout: (label, row, col, object_name)
        buttons = [
            ("sin",  0, 0, "opBtn"), ("cos",  0, 1, "opBtn"), ("tan",  0, 2, "opBtn"),
            ("C",    0, 3, "delBtn"), ("CE",   0, 4, "delBtn"),

            ("log",  1, 0, "opBtn"), ("ln",   1, 1, "opBtn"), ("sqrt", 1, 2, "opBtn"),
            ("(",    1, 3, "opBtn"), (")",    1, 4, "opBtn"),

            ("pow",  2, 0, "opBtn"), ("7",    2, 1, "numBtn"), ("8",    2, 2, "numBtn"),
            ("9",    2, 3, "numBtn"), ("÷",   2, 4, "opBtn"),

            ("pi",   3, 0, "opBtn"), ("4",    3, 1, "numBtn"), ("5",    3, 2, "numBtn"),
            ("6",    3, 3, "numBtn"), ("×",   3, 4, "opBtn"),

            ("e",    4, 0, "opBtn"), ("1",    4, 1, "numBtn"), ("2",    4, 2, "numBtn"),
            ("3",    4, 3, "numBtn"), ("-",   4, 4, "opBtn"),

            ("abs",  5, 0, "opBtn"), ("0",    5, 1, "numBtn"), (".",    5, 2, "numBtn"),
            ("=",    5, 3, "eqBtn"), ("+",   5, 4, "opBtn"),
        ]

        grid = QGridLayout()
        grid.setSpacing(12)
        for label, row, col, obj_name in buttons:
            btn = QPushButton(label)
            btn.setFixedSize(70, 60)
            btn.setObjectName(obj_name)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn.clicked.connect(lambda checked, t=label: self._on_button_click(t))
            grid.addWidget(btn, row, col)

        layout.addLayout(grid)
        return frame

    def _build_history_panel(self) -> QFrame:
        """Build the calculation history panel."""
        frame = QFrame()
        frame.setObjectName("historyFrame")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("History")
        title.setObjectName("historyTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.history_list = QListWidget()
        self.history_list.setMinimumWidth(240)
        self.history_list.setWordWrap(True)
        self.history_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.history_list.itemClicked.connect(self._on_history_click)

        clear_btn = QPushButton("Clear History")
        clear_btn.setObjectName("clearHistBtn")
        clear_btn.setFixedHeight(45)
        clear_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        clear_btn.clicked.connect(self._clear_history)

        layout.addWidget(title)
        layout.addWidget(self.history_list)
        layout.addWidget(clear_btn)
        return frame

    # ────────────────────────────── LOGIC ────────────────────────────────────

    def keyPressEvent(self, event):
        """Handle keyboard input for the calculator."""
        key = event.key()
        text = event.text()

        if key in (Qt.Key.Key_Enter, Qt.Key.Key_Return, Qt.Key.Key_Equal):
            self._evaluate()
        elif key == Qt.Key.Key_Backspace:
            self._backspace()
        elif key == Qt.Key.Key_Delete:
            self._reset()
        elif key == Qt.Key.Key_Escape:
            self._reset()
        elif text:
            if text in "0123456789.+-*/^()":
                if text == "*":
                    self._append_token("×")
                elif text == "/":
                    self._append_token("÷")
                else:
                    self._append_token(text)
        else:
            super().keyPressEvent(event)

    def _on_button_click(self, text: str):
        """Route button presses to the correct handler."""
        if text == "C":
            self._reset()
        elif text == "CE":
            self._backspace()
        elif text == "=":
            self._evaluate()
        else:
            self._append_token(text)

    def _reset(self):
        self.current_expression = ""
        self._update_display("")

    def _backspace(self):
        """Remove the last character or the last function token (e.g., 'sin(')."""
        expr = self.current_expression
        # Check if expression ends with a function call like 'sin(' — remove the whole token
        func_tokens = ["sin(", "cos(", "tan(", "log(", "ln(", "sqrt(", "abs(", "pow("]
        for token in func_tokens:
            if expr.endswith(token):
                expr = expr[:-len(token)]
                break
        else:
            expr = expr[:-1]
        self.current_expression = expr
        self._update_display(expr)

    def _evaluate(self):
        """Send current expression to engine, show result, save to history."""
        if not self.current_expression:
            return

        result = self.engine.evaluate(self.current_expression)

        # Display the result
        self._update_display(result)

        # Save to history only on success
        self.history_mgr.add_entry(self.current_expression, result)
        self._refresh_history()

        # After equals: if result is a valid number, keep it so user can continue chaining
        if result.startswith("Error"):
            self.current_expression = ""
        else:
            self.current_expression = result

    def _append_token(self, text: str):
        """Append a token to the current expression string."""
        # Functions that need an opening parenthesis automatically added
        func_buttons = ["sin", "cos", "tan", "log", "ln", "sqrt", "abs", "pow"]
        if text in func_buttons:
            self.current_expression += text + "("
        elif text in ("pi", "e"):
            # Constants — insert numeric value only if they are stand-alone
            self.current_expression += text
        else:
            self.current_expression += text

        self._update_display(self.current_expression)

    def _update_display(self, text: str):
        """Update display text and auto-scale font based on content length."""
        if len(text) > 22:
            font_size = self._DISPLAY_FONT_SMALL
        elif len(text) > 14:
            font_size = self._DISPLAY_FONT_MEDIUM
        else:
            font_size = self._DISPLAY_FONT_LARGE

        # Apply font size inline — only modifies font-size within existing stylesheet
        self.display.setStyleSheet(
            f"font-size: {font_size}px; font-weight: bold;"
        )
        self.display.setText(text)

    # ──────────────────────────── HISTORY ────────────────────────────────────

    def _refresh_history(self):
        """Reload history list from the HistoryManager (newest at top)."""
        self.history_list.clear()
        for entry in reversed(self.history_mgr.get_history()):
            self.history_list.addItem(f"{entry['expression']}\n= {entry['result']}")

    def _on_history_click(self, item):
        """Load a clicked history expression back into the display."""
        # Format is  "expression\n= result"
        raw = item.text().split("\n=")[0].strip()
        self.current_expression = raw
        self._update_display(raw)

    def _clear_history(self):
        self.history_mgr.clear_history()
        self._refresh_history()

    # ──────────────────────────── THEME ──────────────────────────────────────

    def _apply_dark_theme(self):
        stylesheet = '''
        /* ── Theme: Black and Green ── */
        QMainWindow {
            background-color: #080a08;
        }
        QWidget {
            font-family: "Segoe UI", "Roboto", "Inter", sans-serif;
            color: #00FF41;
            background-color: #080a08;
        }

        /* ── Panels ── */
        QFrame#calcFrame, QFrame#historyFrame {
            background-color: #0b0f0b;
            border-radius: 16px;
            border: 1px solid #142a14;
        }

        /* ── Display ── */
        QLineEdit {
            background-color: #000000;
            border: 2px solid #142a14;
            color: #00FF41;
            border-radius: 12px;
            font-size: 40px;
            font-weight: bold;
            padding: 10px 20px;
        }
        QLineEdit:focus {
            border: 2px solid #00FF41;
        }

        /* ── Mode Label ── */
        QLabel#modeLabel {
            font-size: 13px;
            font-weight: 600;
            color: #00cc00;
            padding-left: 4px;
        }

        /* ── History Title ── */
        QLabel#historyTitle {
            font-size: 20px;
            font-weight: 800;
            color: #00FF41;
            letter-spacing: 1px;
        }

        /* ── History List ── */
        QListWidget {
            background-color: #000000;
            border: 2px solid #142a14;
            color: #00FF41;
            border-radius: 12px;
            padding: 8px;
            font-size: 14px;
            outline: none;
        }
        QListWidget::item {
            padding: 10px;
            border-bottom: 1px solid #142a14;
            border-radius: 6px;
            margin-bottom: 3px;
        }
        QListWidget::item:hover {
            background-color: #0d1a0d;
        }
        QListWidget::item:selected {
            background-color: #00FF41;
            color: #000000;
            font-weight: bold;
        }

        /* ── General Buttons ── */
        QPushButton {
            border: none;
            border-radius: 12px;
            font-size: 18px;
            font-weight: 600;
        }

        /* Number Buttons */
        QPushButton#numBtn {
            background-color: #121a12;
            color: #00FF41;
        }
        QPushButton#numBtn:hover   { background-color: #1c2e1c; }
        QPushButton#numBtn:pressed { background-color: #2b452b; }

        /* Operator / Function Buttons */
        QPushButton#opBtn {
            background-color: #0d1c0d;
            color: #39FF14;
        }
        QPushButton#opBtn:hover   { background-color: #163316; }
        QPushButton#opBtn:pressed { background-color: #39FF14; color: #000000; }

        /* Equals Button */
        QPushButton#eqBtn {
            background-color: #00cc00;
            color: #000000;
            font-size: 22px;
            font-weight: 800;
        }
        QPushButton#eqBtn:hover   { background-color: #00FF41; }
        QPushButton#eqBtn:pressed { background-color: #33ff66; }

        /* Clear / Delete Buttons */
        QPushButton#delBtn {
            background-color: #240a0a;
            color: #ff3333;
        }
        QPushButton#delBtn:hover   { background-color: #3d1111; }
        QPushButton#delBtn:pressed { background-color: #ff3333; color: #000000;}

        /* Clear History Button */
        QPushButton#clearHistBtn {
            background-color: #121a12;
            color: #ff3333;
            font-size: 15px;
        }
        QPushButton#clearHistBtn:hover {
            background-color: #240a0a;
            border: 1px solid #ff3333;
        }
        '''
        self.setStyleSheet(stylesheet)
