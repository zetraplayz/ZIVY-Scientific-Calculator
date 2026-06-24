import json
import os

class HistoryManager:
    """Manages the history of calculations by saving them to a JSON file.
    
    The history file is saved next to this module file (src/utils/history.json),
    ensuring consistent paths regardless of which directory the app is launched from.
    """

    # Anchor path to the directory where THIS file lives, not the CWD
    _MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
    MAX_HISTORY = 100

    def __init__(self, filename="history.json"):
        import sys
        if getattr(sys, 'frozen', False):
            # Running as PyInstaller executable
            base_dir = os.path.dirname(sys.executable)
        else:
            # Running from source
            base_dir = os.path.dirname(os.path.abspath(__file__))
            
        self.filepath = os.path.join(base_dir, filename)
        self.history: list[dict] = self._load()

    def _load(self) -> list:
        """Load history from disk. Returns empty list if file is missing or corrupt."""
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Validate structure — must be a list of dicts with expected keys
                if isinstance(data, list):
                    return [
                        entry for entry in data
                        if isinstance(entry, dict)
                        and "expression" in entry
                        and "result" in entry
                    ]
        except (json.JSONDecodeError, IOError, OSError):
            pass
        return []

    def _save(self):
        """Persist history to disk atomically."""
        try:
            # Write to a temp file first, then rename for atomic write
            tmp_path = self.filepath + ".tmp"
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=4, ensure_ascii=False)
            os.replace(tmp_path, self.filepath)
        except (IOError, OSError) as e:
            print(f"[HistoryManager] Failed to save history: {e}")

    def add_entry(self, expression: str, result: str):
        """Add a new entry. Errors and empty results are never stored."""
        if not expression or not result:
            return
        if result.startswith("Error"):
            return

        entry = {"expression": expression.strip(), "result": result.strip()}
        # Avoid duplicate consecutive entries
        if self.history and self.history[-1] == entry:
            return

        self.history.append(entry)

        # Keep only the most recent MAX_HISTORY entries
        if len(self.history) > self.MAX_HISTORY:
            self.history = self.history[-self.MAX_HISTORY:]

        self._save()

    def get_history(self) -> list[dict]:
        """Return a copy of the history list (newest last)."""
        return list(self.history)

    def clear_history(self):
        """Remove all history entries and update the file on disk."""
        self.history = []
        self._save()
