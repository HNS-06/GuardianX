import os
from datetime import datetime
from typing import List

try:
    import readline
    HAS_READLINE = True
except ImportError:
    HAS_READLINE = False

from guardianx.theme import dim, bright


class CommandHistory:
    def __init__(self, max_size: int = 1000, history_file: str = None):
        self.max_size = max_size
        self.history_file = history_file or os.path.expanduser("~/.guardianx_history")
        self._load_history()

    def _load_history(self):
        if not HAS_READLINE:
            return
        try:
            readline.read_history_file(self.history_file)
        except (FileNotFoundError, PermissionError):
            pass

    def _save_history(self):
        if not HAS_READLINE:
            return
        try:
            readline.write_history_file(self.history_file)
        except (PermissionError, OSError):
            pass

    def add(self, command: str):
        if not HAS_READLINE:
            return
        if command.strip():
            readline.add_history(command.strip())
            self._trim()
            self._save_history()

    def _trim(self):
        if not HAS_READLINE:
            return
        length = readline.get_current_history_length()
        if length > self.max_size:
            excess = length - self.max_size
            for _ in range(excess):
                readline.remove_history_item(0)

    def search(self, pattern: str) -> List[str]:
        if not HAS_READLINE:
            return []
        results = []
        length = readline.get_current_history_length()
        for i in range(length):
            item = readline.get_history_item(i + 1)
            if item and pattern.lower() in item.lower():
                results.append(item)
        return results

    def get_recent(self, n: int = 10) -> List[str]:
        if not HAS_READLINE:
            return []
        length = readline.get_current_history_length()
        start = max(0, length - n)
        return [
            readline.get_history_item(i + 1)
            for i in range(start, length)
            if readline.get_history_item(i + 1)
        ]

    def clear(self):
        if not HAS_READLINE:
            return
        readline.clear_history()
        self._save_history()

    def render_history(self, n: int = 20):
        recent = self.get_recent(n)
        print()
        print(f"  {bright('Command History')}")
        print(f"  {'-' * 50}")
        for i, cmd in enumerate(reversed(recent), 1):
            print(f"  {dim(f'{i:>3}.')} {cmd}")
        print()