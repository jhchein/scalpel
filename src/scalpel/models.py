"""Core data classes for Scalpel."""

from dataclasses import dataclass, field
from enum import Enum


class MatchStrategy(Enum):
    """Strategy for matching SEARCH text in document."""

    EXACT = "exact"  # Exact match (after normalization)
    WHITESPACE_FLEXIBLE = "whitespace"  # Collapse whitespace differences (future)
    FUZZY = "fuzzy"  # Fuzzy matching with threshold (future)


@dataclass(frozen=True)
class MatchOptions:
    """Options controlling how SEARCH text is matched."""

    normalize_line_endings: bool = True  # Convert \r\n and \r to \n
    normalize_trailing_whitespace: bool = True  # Strip trailing whitespace per line
    normalize_tabs_to_spaces: int | None = None  # Convert tabs to N spaces (None = no conversion)
    strategy: MatchStrategy = MatchStrategy.EXACT

    # Future extension points (not implemented in Phase 0)
    # fuzzy_threshold: float = 0.9  # For FUZZY strategy


@dataclass(frozen=True)
class EditOperation:
    """A single SEARCH/REPLACE operation."""

    search: str  # Text to find (will be normalized before matching)
    replace: str  # Text to substitute


@dataclass
class MatchDetail:
    """Result of attempting to match one EditOperation."""

    operation: EditOperation
    matched: bool
    line_number: int | None = None  # 1-based, if matched
    context: str | None = None  # Nearby text for debugging
    normalized_search: str | None = None  # What we actually searched for (after normalization)


@dataclass
class PatchResult:
    """Result of applying all edit operations."""

    success: bool
    original_text: str
    patched_text: str | None  # None if any operation failed
    match_details: list[MatchDetail] = field(default_factory=list)
    options_used: MatchOptions = field(default_factory=MatchOptions)

    @property
    def failed_operations(self) -> list[EditOperation]:
        """Return list of operations that failed to match."""
        return [m.operation for m in self.match_details if not m.matched]
