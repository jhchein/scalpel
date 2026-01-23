"""
Scalpel - Surgical document editing with SEARCH/REPLACE blocks.

Core library for parsing and applying SEARCH/REPLACE edit operations.
"""

# Core library exports
from scalpel.models import (
    EditOperation,
    MatchDetail,
    MatchOptions,
    MatchStrategy,
    PatchResult,
)
from scalpel.parser import parse
from scalpel.patcher import apply, normalize
from scalpel.diff import colorize_diff, generate_diff

__version__ = "0.1.0"

__all__ = [
    # Data types
    "EditOperation",
    "PatchResult",
    "MatchDetail",
    "MatchOptions",
    "MatchStrategy",
    # Core functions
    "parse",
    "apply",
    "normalize",
    "generate_diff",
    "colorize_diff",
]
