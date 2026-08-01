from typing import List
from guardianx.theme import (
    green, cyan, yellow, red, bright, dim, bold,
    section, separator, panel, box, table,
)


class ThemeManager:
    THEMES = {
        "claude_dark": {
            "name": "Claude Code Dark",
            "primary": "green",
            "secondary": "cyan",
            "accent": "amber",
            "background": "dark",
            "border": "box",
        },
        "cyberpunk": {
            "name": "Cyberpunk",
            "primary": "magenta",
            "secondary": "cyan",
            "accent": "yellow",
            "background": "dark",
            "border": "double",
        },
        "minimal": {
            "name": "Minimal",
            "primary": "white",
            "secondary": "dim",
            "accent": "green",
            "background": "light",
            "border": "simple",
        },
        "ocean": {
            "name": "Ocean",
            "primary": "blue",
            "secondary": "cyan",
            "accent": "green",
            "background": "dark",
            "border": "box",
        },
    }

    def __init__(self, theme_name: str = "claude_dark"):
        self.theme_name = theme_name
        self.theme = self.THEMES.get(theme_name, self.THEMES["claude_dark"])

    def set_theme(self, theme_name: str) -> bool:
        if theme_name in self.THEMES:
            self.theme_name = theme_name
            self.theme = self.THEMES[theme_name]
            return True
        return False

    def list_themes(self) -> List[str]:
        return list(self.THEMES.keys())

    def get_theme_info(self) -> dict:
        return {
            "name": self.theme_name,
            "display_name": self.theme["name"],
            "primary": self.theme["primary"],
            "secondary": self.theme["secondary"],
            "accent": self.theme["accent"],
            "background": self.theme["background"],
            "border": self.theme["border"],
        }

    def render_theme_selector(self):
        print(section("Theme Selector"))
        print()
        for name, theme in self.THEMES.items():
            marker = ">" if name == self.theme_name else " "
            print(f"  {marker} {bright(name):<16} {theme['name']}")
        print()