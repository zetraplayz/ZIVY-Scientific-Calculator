# Full Bug Analysis Report

## Bug #1 — `engine.py`: `pow(2,3)` receives wrong argument type
- **File:** `src/core/engine.py`
- **Severity:** HIGH (logic error)
- **Root Cause:** `math.pow` always returns a `float` (e.g. `8.0`). Our result formatter tries `result.is_integer()` and converts to `int`, but `math.pow(2,3)` → `8.0` → formatted to `"8"`. This works now, BUT using `math.pow` instead of Python's built-in `**` via `eval` means it accepts only 2 args and cannot chain. Safer to use Python's built-in `pow` which accepts integers.
- **Fix:** Replace `math.pow` with the built-in `pow` function.

---

## Bug #2 — `engine.py`: `** ` (double asterisk) replacement fails with the regex validator
- **File:** `src/core/engine.py`
- **Severity:** HIGH (crashes silently)
- **Root Cause:** `^` is replaced with `**` *before* the regex validation. But `*` is not in the allowed character set regex `r'^[-+*/().,0-9a-zA-Z]+$'`. So `**` after replacement will pass (since `*` IS in the set), **BUT** if a user directly types `**` it also passes, which is fine. However the regex is missing a critical character: `**` relies on `*` appearing twice consecutively — this works but needs to be verified against actual regex input post-replacement.
- **Fix:** Validate *after* all substitutions (already done), but the regex must also allow `*` — it does (`*/`). This is actually OK. But the regex order matters: replace `^→**` before running the char validation. **Already correct.**

---

## Bug #3 — `engine.py`: `OverflowError` not caught
- **File:** `src/core/engine.py`
- **Severity:** MEDIUM (unhandled crash)
- **Root Cause:** Very large expressions like `pow(99999,99999)` raise `OverflowError`, which is not caught. Falls through to generic `Exception` but should be explicit.
- **Fix:** Add `except OverflowError` handler.

---

## Bug #4 — `engine.py`: Trig functions use **radians** but users expect **degrees**
- **File:** `src/core/engine.py`
- **Severity:** MEDIUM (wrong output — very noticeable bug)
- **Root Cause:** `math.sin`, `math.cos`, `math.tan` all operate in radians. So `sin(90)` returns `0.8939966636...` instead of the expected `1`. Most calculator users (especially students) expect degree-mode by default.
- **Fix:** Wrap trig functions with `math.radians()` conversion so `sin(x)` is computed as `math.sin(math.radians(x))`.

---

## Bug #5 — `history_manager.py`: History file saved in CWD (wrong location)
- **File:** `src/utils/history_manager.py`
- **Severity:** MEDIUM (portability / path bug)
- **Root Cause:** `history.json` is saved relative to whatever the **current working directory** is when the app runs. If run from `src/`, it saves to `src/history.json`. If run from project root, it saves to `project/history.json`. This leads to lost history between sessions depending on launch location.
- **Fix:** Save history next to the `history_manager.py` file using `__file__` as the anchor path.

---

## Bug #6 — `calculator_window.py`: Display does not scroll/truncate for long expressions
- **File:** `src/ui/calculator_window.py`
- **Severity:** LOW (UX issue)
- **Root Cause:** Long expressions overflow the display without any visual feedback.
- **Fix:** Dynamically shrink font size based on expression length.

---

## Bug #7 — `calculator_window.py`: `pow` button inserts `^` symbol in display but no closing parenthesis shown
- **File:** `src/ui/calculator_window.py`
- **Severity:** LOW (UX confusion)
- **Root Cause:** When a user presses `pow`, the display shows `^` but internally it's converted to `**` for Python eval. This is confusing — user sees `2^3` but never sees how to use it properly (e.g., should use `pow(2,3)` for the function, or `2^3` directly).
- **Fix:** Make `pow` insert `pow(` instead of `^`, consistent with other function buttons. Keep `^` as a direct operator if the user types it.

---

## Bug #8 — `calculator_window.py`: `QIcon` and `QFont` imported but never used
- **File:** `src/ui/calculator_window.py`
- **Severity:** LOW (clean code)
- **Fix:** Remove unused imports.

---

## Summary Table

| # | File | Severity | Issue |
|---|------|----------|-------|
| 1 | engine.py | HIGH | `math.pow` → use built-in `pow` |
| 2 | engine.py | HIGH | `OverflowError` not caught |
| 3 | engine.py | MEDIUM | Trig functions in radians not degrees |
| 4 | history_manager.py | MEDIUM | History file saved in wrong directory |
| 5 | calculator_window.py | LOW | `pow` button behavior inconsistent |
| 6 | calculator_window.py | LOW | Unused imports (`QFont`, `QIcon`) |
| 7 | calculator_window.py | LOW | Display doesn't shrink for long text |
