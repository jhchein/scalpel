"""Colorized console logging for Scalpel CLI."""

import sys

# ANSI color codes
_CYAN = "\033[96m"
_GREEN = "\033[92m"
_YELLOW = "\033[93m"
_RED = "\033[91m"
_DIM = "\033[2m"
_BOLD = "\033[1m"
_RESET = "\033[0m"


def _supports_color() -> bool:
    """Check if the terminal supports color output."""
    # Check for NO_COLOR environment variable
    import os

    if os.environ.get("NO_COLOR"):
        return False

    # Check if stdout is a TTY
    if not hasattr(sys.stdout, "isatty") or not sys.stdout.isatty():
        return False

    # On Windows, enable ANSI escape sequences
    if sys.platform == "win32":
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            # Enable ANSI escape sequences on Windows 10+
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            pass  # If it fails, we'll try anyway

    return True


_USE_COLOR = _supports_color()


def _colorize(text: str, color: str) -> str:
    """Apply color if terminal supports it."""
    if _USE_COLOR:
        return f"{color}{text}{_RESET}"
    return text


def section(title: str) -> None:
    """Print section header: === TITLE ==="""
    header = f"=== {title.upper()} ==="
    print(_colorize(header, _BOLD + _CYAN))


def info(message: str) -> None:
    """Print info message (cyan)."""
    print(_colorize(message, _CYAN))


def success(message: str) -> None:
    """Print success message (green)."""
    print(_colorize(f"✓ {message}", _GREEN))


def warning(message: str) -> None:
    """Print warning message (yellow)."""
    print(_colorize(f"⚠ {message}", _YELLOW))


def error(message: str) -> None:
    """Print error message (red)."""
    print(_colorize(f"✗ {message}", _RED), file=sys.stderr)


def debug(message: str) -> None:
    """Print debug message (dim)."""
    print(_colorize(message, _DIM))


def banner() -> None:
    """Print the Scalpel banner."""
    print()
    print(_colorize("╔═══════════════════════════════════════╗", _CYAN))
    print(_colorize("║  Scalpel - Surgical Document Editing  ║", _CYAN))
    print(_colorize("╚═══════════════════════════════════════╝", _CYAN))
    print()
