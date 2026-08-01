try:
    import readline
    HAS_READLINE = True
except ImportError:
    HAS_READLINE = False

from typing import List


class TabCompleter:
    def __init__(self, commands: List[str] = None):
        self.commands = commands or []
        self.subcommands = {}

    def register_commands(self, commands: List[str]):
        self.commands = commands

    def register_subcommands(self, command: str, subcommands: List[str]):
        self.subcommands[command] = subcommands

    def complete(self, text: str, state: int) -> str:
        if not HAS_READLINE:
            return None
        line = readline.get_line_buffer()
        words = line.split()

        if not words:
            matches = [c for c in self.commands if c.startswith(text)]
        else:
            current_word = words[-1] if line.endswith(" ") else words[-1]
            prefix = current_word

            if len(words) == 1 and words[0] in self.subcommands:
                parent = words[0]
                matches = [
                    s for s in self.subcommands[parent]
                    if s.startswith(prefix)
                ]
            else:
                matches = [c for c in self.commands if c.startswith(prefix)]

        if state < len(matches):
            return matches[state]
        return None

    def set_completer(self):
        if not HAS_READLINE:
            return
        readline.set_completer(self.complete)
        readline.parse_and_bind("tab: complete")

    def get_suggestions(self, prefix: str) -> List[str]:
        return [c for c in self.commands if c.startswith(prefix)]