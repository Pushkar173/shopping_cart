"""
Utils Module (Terminal UI Formatting, Color Engine, & Input Validation)
========================================================================

This module provides terminal enhancement tools, ANSI color palettes,
ASCII box/table generation, loading animations, and robust input validation.

Pure Standard Library Implementation (No external pip dependencies).
"""

import sys
import time
from typing import List, Any, Callable, Optional


class Colors:
    """
    ANSI Escape Sequences for terminal styling.
    """
    RESET = "\033[0m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"

    # Foreground Colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright Foreground
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"

    # Background Colors
    BG_BLUE = "\033[44m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_RED = "\033[41m"
    HEADER = "\033[95m"


def colorize(text: str, color_code: str) -> str:
    """Wrap string with ANSI escape codes."""
    return f"{color_code}{text}{Colors.RESET}"


def show_loading_animation(message: str = "Processing", duration_sec: float = 0.4):
    """
    Display a smooth terminal spinner animation.

    Time Complexity: O(1)
    """
    spinners = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    end_time = time.time() + duration_sec
    idx = 0
    while time.time() < end_time:
        sys.stdout.write(f"\r{Colors.CYAN}{spinners[idx % len(spinners)]}{Colors.RESET} {message}...")
        sys.stdout.flush()
        time.sleep(0.05)
        idx += 1
    sys.stdout.write("\r" + " " * (len(message) + 20) + "\r")
    sys.stdout.flush()


def print_banner(title: str, subtitle: str = ""):
    """
    Print styled ASCII header banner.
    """
    width = 65
    print("\n" + colorize("=" * width, Colors.CYAN))
    print(colorize(f" {title.upper():^{width-2}} ", Colors.BOLD + Colors.HEADER))
    if subtitle:
        print(colorize(f" {subtitle:^{width-2}} ", Colors.CYAN))
    print(colorize("=" * width, Colors.CYAN))


def render_table(headers: List[str], rows: List[List[Any]], align_right: Optional[List[int]] = None) -> str:
    """
    Render formatted ASCII table grid from raw rows and headers.

    Time Complexity: O(rows * cols)
    """
    if not rows:
        return colorize("  [ No items found ]", Colors.YELLOW)

    num_cols = len(headers)
    align_right_cols = align_right or []

    # Calculate column widths
    col_widths = [len(str(h)) for h in headers]
    for row in rows:
        for i in range(num_cols):
            val_str = str(row[i])
            if len(val_str) > col_widths[i]:
                col_widths[i] = len(val_str)

    # Format separator
    sep_line = "+" + "+".join(["-" * (w + 2) for w in col_widths]) + "+"

    # Header line
    header_cells = []
    for i, h in enumerate(headers):
        header_cells.append(f" {str(h):^{col_widths[i]}} ")
    header_str = "|" + "|".join(header_cells) + "|"

    # Data lines
    row_strings = []
    for row in rows:
        cells = []
        for i in range(num_cols):
            val = str(row[i])
            if i in align_right_cols:
                cell = f" {val:>{col_widths[i]}} "
            else:
                cell = f" {val:<{col_widths[i]}} "
            cells.append(cell)
        row_strings.append("|" + "|".join(cells) + "|")

    output = [
        colorize(sep_line, Colors.CYAN),
        colorize(header_str, Colors.BOLD + Colors.BRIGHT_CYAN),
        colorize(sep_line, Colors.CYAN)
    ]
    for r_str in row_strings:
        output.append(r_str)
    output.append(colorize(sep_line, Colors.CYAN))

    return "\n".join(output)


# =============================================================================
# INPUT VALIDATION UTILITIES
# =============================================================================

def get_valid_int(prompt: str, min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
    """
    Prompt user for integer input with bounds validation.
    """
    while True:
        try:
            val_str = input(colorize(prompt, Colors.BOLD)).strip()
            val = int(val_str)
            if min_val is not None and val < min_val:
                print(colorize(f" Error: Value must be at least {min_val}.", Colors.RED))
                continue
            if max_val is not None and val > max_val:
                print(colorize(f" Error: Value cannot exceed {max_val}.", Colors.RED))
                continue
            return val
        except ValueError:
            print(colorize(" Error: Invalid integer. Please enter a valid number.", Colors.RED))


def get_valid_float(prompt: str, min_val: Optional[float] = None) -> float:
    """
    Prompt user for float input with non-negative validation.
    """
    while True:
        try:
            val_str = input(colorize(prompt, Colors.BOLD)).strip()
            val = float(val_str)
            if min_val is not None and val < min_val:
                print(colorize(f" Error: Value must be at least {min_val}.", Colors.RED))
                continue
            return val
        except ValueError:
            print(colorize(" Error: Invalid float number. Please re-enter.", Colors.RED))


def get_valid_string(prompt: str, allow_empty: bool = False) -> str:
    """
    Prompt user for non-empty string input.
    """
    while True:
        val = input(colorize(prompt, Colors.BOLD)).strip()
        if not val and not allow_empty:
            print(colorize(" Error: Field cannot be empty.", Colors.RED))
            continue
        return val
