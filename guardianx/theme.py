import os
import sys

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

BG_DARK = "\033[48;5;235m"
BG_PANEL = "\033[48;5;236m"
BG_HEADER = "\033[48;5;234m"

FG_DEFAULT = "\033[38;5;245m"
FG_BRIGHT = "\033[38;5;250m"
FG_DIM = "\033[38;5;240m"
FG_GREEN = "\033[38;5;40m"
FG_CYAN = "\033[38;5;45m"
FG_YELLOW = "\033[38;5;220m"
FG_RED = "\033[38;5;196m"
FG_MAGENTA = "\033[38;5;201m"
FG_BLUE = "\033[38;5;33m"
FG_WHITE = "\033[38;5;255m"
FG_ORANGE = "\033[38;5;208m"


def supports_color():
    if os.environ.get("NO_COLOR") is not None:
        return False
    if not hasattr(sys.stdout, "isatty"):
        return False
    return sys.stdout.isatty()


NO_COLOR = not supports_color()


def _c(code, text):
    if NO_COLOR:
        return text
    return f"{code}{text}{RESET}"


def green(text):
    return _c(FG_GREEN, text)


def cyan(text):
    return _c(FG_CYAN, text)


def yellow(text):
    return _c(FG_YELLOW, text)


def red(text):
    return _c(FG_RED, text)


def magenta(text):
    return _c(FG_MAGENTA, text)


def blue(text):
    return _c(FG_BLUE, text)


def white(text):
    return _c(FG_WHITE, text)


def bright(text):
    return _c(FG_BRIGHT, text)


def dim(text):
    return _c(FG_DIM, text)


def orange(text):
    return _c(FG_ORANGE, text)


def bold(text):
    return _c(BOLD, text)


def panel(text, width=80):
    lines = text.split("\n")
    max_len = max(len(line) for line in lines) if lines else 0
    inner = min(max_len + 4, width - 2)
    border = "╭" + "─" * (inner - 2) + "╮"
    bottom = "╰" + "─" * (inner - 2) + "╯"
    result = [border]
    for line in lines:
        padded = line.ljust(inner - 2)
        result.append(f"│ {padded} │")
    result.append(bottom)
    return "\n".join(result)


def header_bar(title, width=80):
    left = "╔" + "═" * (width - 2) + "╗"
    mid = f"║ {title.center(width - 4)} ║"
    right = "╚" + "═" * (width - 2) + "╝"
    return f"{left}\n{mid}\n{right}"


def section(title, width=80):
    bar = "─" * width
    return f"\n{bar}\n  {bold(title)}\n{bar}"


def separator(width=80):
    return "─" * width


def dim_separator(width=80):
    return dim("─" * width)


def box(text, width=80):
    lines = text.split("\n")
    max_len = max(len(l) for l in lines) if lines else 0
    w = min(max_len + 4, width - 2)
    top = "┌" + "─" * (w - 2) + "┐"
    bottom = "└" + "─" * (w - 2) + "┘"
    result = [top]
    for line in lines:
        padded = line.ljust(w - 2)
        result.append(f"│ {padded} │")
    result.append(bottom)
    return "\n".join(result)


def status_dot(status):
    if status == "online":
        return green("● ONLINE")
    elif status == "offline":
        return red("● OFFLINE")
    elif status == "locked":
        return yellow("● LOCKED")
    elif status == "warning":
        return orange("● WARNING")
    elif status == "secure":
        return cyan("● SECURE")
    return dim("● UNKNOWN")


def progress_bar(current, total, width=30):
    if total == 0:
        return "[>" + " " * (width - 2) + "]"
    pct = current / total
    filled = int(width * pct)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {int(pct * 100)}%"


def table(headers, rows, col_widths=None):
    if col_widths is None:
        max_cols = len(headers)
        col_widths = []
        for i in range(max_cols):
            max_w = len(str(headers[i]))
            for row in rows:
                if i < len(row):
                    max_w = max(max_w, len(str(row[i])))
            col_widths.append(max_w + 2)

    header_line = "│"
    for i, h in enumerate(headers):
        header_line += f" {str(h).ljust(col_widths[i])} │"

    sep = "├" + "┼".join("─" * (w + 2) for w in col_widths) + "┤"

    lines = [header_line, sep]
    for row in rows:
        row_line = "│"
        for i, cell in enumerate(row):
            row_line += f" {str(cell).ljust(col_widths[i])} │"
        lines.append(row_line)

    return "\n".join(lines)


def info_row(label, value, width=40):
    lbl = dim(f"{label}:")
    val = bright(str(value))
    return f"  {lbl} {val}"


def badge(text, color=FG_GREEN):
    if NO_COLOR:
        return f"[{text}]"
    return _c(color, f" [{text}] ")


def spinner_frames():
    return ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")