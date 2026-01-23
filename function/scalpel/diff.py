"""Diff generation and display utilities."""

import difflib


def generate_diff(
    original: str,
    modified: str,
    context_lines: int = 3,
    from_file: str = "original",
    to_file: str = "modified",
) -> str:
    """
    Generate unified diff between two texts.

    Args:
        original: Original text
        modified: Modified text
        context_lines: Number of unchanged lines to show around changes
        from_file: Label for original file in diff header
        to_file: Label for modified file in diff header

    Returns:
        Unified diff string (without color codes)
    """
    original_lines = original.splitlines(keepends=True)
    modified_lines = modified.splitlines(keepends=True)

    # Ensure last line has newline for cleaner diff
    if original_lines and not original_lines[-1].endswith("\n"):
        original_lines[-1] += "\n"
    if modified_lines and not modified_lines[-1].endswith("\n"):
        modified_lines[-1] += "\n"

    diff = difflib.unified_diff(
        original_lines,
        modified_lines,
        fromfile=from_file,
        tofile=to_file,
        n=context_lines,
    )

    return "".join(diff)


# ANSI color codes
_RED = "\033[91m"
_GREEN = "\033[92m"
_CYAN = "\033[96m"
_RESET = "\033[0m"
_DIM = "\033[2m"


def colorize_diff(diff_text: str) -> str:
    """
    Add ANSI color codes to diff output.

    Args:
        diff_text: Plain unified diff

    Returns:
        Diff with red (removals) and green (additions) color codes
    """
    lines = []

    for line in diff_text.splitlines(keepends=True):
        if line.startswith("---") or line.startswith("+++"):
            # File headers
            lines.append(f"{_CYAN}{line}{_RESET}")
        elif line.startswith("@@"):
            # Hunk headers
            lines.append(f"{_CYAN}{line}{_RESET}")
        elif line.startswith("-"):
            # Removed lines
            lines.append(f"{_RED}{line}{_RESET}")
        elif line.startswith("+"):
            # Added lines
            lines.append(f"{_GREEN}{line}{_RESET}")
        else:
            # Context lines
            lines.append(f"{_DIM}{line}{_RESET}")

    return "".join(lines)
