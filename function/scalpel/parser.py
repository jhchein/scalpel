"""Parser for SEARCH/REPLACE blocks."""

import re

from scalpel.models import EditOperation

# Markers for SEARCH/REPLACE blocks (Git-style conflict markers)
SEARCH_START = "<<<<<<< SEARCH"
DIVIDER = "======="
REPLACE_END = ">>>>>>> REPLACE"

# Regex pattern to extract blocks
# Non-greedy matching for content between markers
# The replace section can be empty (for deletions)
BLOCK_PATTERN = re.compile(
    rf"^{re.escape(SEARCH_START)}\n"
    rf"(.*?)\n"
    rf"^{re.escape(DIVIDER)}\n?"
    rf"(.*?)"
    rf"^{re.escape(REPLACE_END)}$",
    re.MULTILINE | re.DOTALL,
)


def _normalize_line_endings(text: str) -> str:
    """Convert all line endings to Unix-style (\\n)."""
    # First convert \r\n (Windows) to \n, then \r (old Mac) to \n
    return text.replace("\r\n", "\n").replace("\r", "\n")


def parse(text: str, normalize_line_endings: bool = True) -> list[EditOperation]:
    """
    Extract SEARCH/REPLACE blocks from text.

    Args:
        text: Raw text containing zero or more SEARCH/REPLACE blocks
        normalize_line_endings: Convert \\r\\n to \\n in extracted blocks (default True)

    Returns:
        List of EditOperation objects, in order of appearance.
        Empty list if no valid blocks found.

    Note:
        Line endings are normalized by default to ensure consistent
        matching regardless of the model's output format.
    """
    if normalize_line_endings:
        text = _normalize_line_endings(text)

    operations: list[EditOperation] = []

    for match in BLOCK_PATTERN.finditer(text):
        search_text = match.group(1)
        replace_text = match.group(2)

        # Handle edge case: the regex may capture trailing newline in replace
        # Strip it to get clean content. Empty replace is valid (deletion).
        if replace_text.endswith("\n"):
            replace_text = replace_text[:-1]

        operations.append(
            EditOperation(
                search=search_text,
                replace=replace_text,
            )
        )

    return operations
