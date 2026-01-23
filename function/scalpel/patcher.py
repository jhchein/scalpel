"""Patcher for applying SEARCH/REPLACE operations to documents."""

from scalpel.models import EditOperation, MatchDetail, MatchOptions, MatchStrategy, PatchResult


def normalize(text: str, options: MatchOptions) -> str:
    """
    Normalize text according to options.

    Args:
        text: Raw text to normalize
        options: Normalization settings

    Returns:
        Normalized text (for matching purposes)
    """
    result = text

    # Line endings: \r\n and \r -> \n
    if options.normalize_line_endings:
        result = result.replace("\r\n", "\n").replace("\r", "\n")

    # Trailing whitespace: strip from each line
    if options.normalize_trailing_whitespace:
        lines = result.split("\n")
        result = "\n".join(line.rstrip() for line in lines)

    # Tabs to spaces
    if options.normalize_tabs_to_spaces is not None:
        spaces = " " * options.normalize_tabs_to_spaces
        result = result.replace("\t", spaces)

    return result


def _find_line_number(text: str, position: int) -> int:
    """Find 1-based line number for a position in text."""
    return text[:position].count("\n") + 1


def _get_context(text: str, position: int, context_chars: int = 50) -> str:
    """Get surrounding context for a position."""
    start = max(0, position - context_chars)
    end = min(len(text), position + context_chars)
    return text[start:end]


def _build_position_map(original: str, normalized: str) -> list[int]:
    """
    Build a mapping from normalized positions to original positions.

    Returns a list where map[normalized_pos] = original_pos.
    This is needed because normalization can change string length
    (e.g., \r\n -> \n, tabs -> spaces).
    """
    # For Phase 0, we use a simplified approach:
    # We track how positions shift due to normalization.
    # This works correctly for line endings and trailing whitespace.

    # Simple case: if lengths are equal, positions map 1:1
    if len(original) == len(normalized):
        return list(range(len(normalized)))

    # For now, we'll use a line-based approach which is more robust
    # We find the match in normalized text, determine which line(s) it spans,
    # then find the corresponding position in original text.
    # This is handled in the apply() function directly.
    return []


def apply(
    document: str,
    operations: list[EditOperation],
    options: MatchOptions | None = None,
) -> PatchResult:
    """
    Apply edit operations to document text.

    Args:
        document: Original document text
        operations: List of edit operations to apply (in order)
        options: Matching options (defaults to MatchOptions() if None)

    Returns:
        PatchResult with success status and details.
        If any operation fails to match, success=False and patched_text=None.

    Note:
        Normalization is applied for matching, but the replacement
        is applied to the original document text.
    """
    if options is None:
        options = MatchOptions()

    if options.strategy != MatchStrategy.EXACT:
        raise NotImplementedError(f"Strategy {options.strategy} not implemented in Phase 0")

    match_details: list[MatchDetail] = []
    current_doc = document
    all_matched = True

    for operation in operations:
        # Normalize both document and search text
        normalized_doc = normalize(current_doc, options)
        normalized_search = normalize(operation.search, options)

        # Find the match in normalized document
        match_pos = normalized_doc.find(normalized_search)

        if match_pos == -1:
            # No match found
            match_details.append(
                MatchDetail(
                    operation=operation,
                    matched=False,
                    line_number=None,
                    context=None,
                    normalized_search=normalized_search,
                )
            )
            all_matched = False
            continue

        # Found a match in normalized text.
        # Now we need to find the corresponding position in the original/current document.
        #
        # Strategy: Since normalization only affects:
        # 1. Line endings (\r\n -> \n, \r -> \n)
        # 2. Trailing whitespace (removed)
        # 3. Tabs -> spaces
        #
        # We use a line-based approach:
        # - Find which line the match starts on in normalized text
        # - Find the offset within that line
        # - Locate the same position in the original text

        line_number = _find_line_number(normalized_doc, match_pos)

        # For exact matching after normalization, we need to find the actual
        # substring in the original document that corresponds to the normalized match.
        #
        # Approach: Search for the original search string first (might work if doc is clean)
        # If not found, use line-based mapping.

        original_pos = current_doc.find(operation.search)

        if original_pos != -1:
            # Found exact match in original - use it directly
            match_end = original_pos + len(operation.search)
            current_doc = current_doc[:original_pos] + operation.replace + current_doc[match_end:]
        else:
            # Need to map from normalized position to original position
            # Use line-based mapping: find the line, then search within it
            original_lines = (
                current_doc.split("\n")
                if "\r" not in current_doc
                else current_doc.replace("\r\n", "\n").replace("\r", "\n").split("\n")
            )
            normalized_lines = normalized_doc.split("\n")

            # Find start and end lines of the match in normalized text
            prefix = normalized_doc[:match_pos]
            start_line_idx = prefix.count("\n")

            match_end_pos = match_pos + len(normalized_search)
            prefix_to_end = normalized_doc[:match_end_pos]
            end_line_idx = prefix_to_end.count("\n")

            # Build the original text region that corresponds to these lines
            # Reconstruct with original line endings
            if start_line_idx == end_line_idx:
                # Match is within a single line
                # Find offset within the normalized line
                line_start = len("\n".join(normalized_lines[:start_line_idx])) + (1 if start_line_idx > 0 else 0)
                _ = match_pos - line_start  # offset_in_line (reserved for future use)

                # Get the original line and find corresponding position
                orig_line = original_lines[start_line_idx] if start_line_idx < len(original_lines) else ""
                # Normalize just this line to find the position
                norm_orig_line = normalize(orig_line, options)

                if normalized_search in norm_orig_line:
                    # Find position in normalized line
                    pos_in_norm_line = norm_orig_line.find(normalized_search)
                    # This position should map roughly to original
                    # For trailing whitespace removal, positions before the trailing whitespace are 1:1
                    # For tab expansion, we'd need more complex mapping

                    # Simplified: assume positions map 1:1 for most cases
                    # This works for line ending and trailing whitespace normalization
                    original_pos = sum(len(line) + 1 for line in original_lines[:start_line_idx])  # +1 for \n
                    if start_line_idx == 0:
                        original_pos = 0
                    original_pos += pos_in_norm_line

                    # Find end position: search for the original search text from this position
                    search_region = current_doc[original_pos:]
                    # Try to find a match that, when normalized, equals our search
                    found = False
                    for length in range(len(normalized_search), len(search_region) + 1):
                        candidate = search_region[:length]
                        if normalize(candidate, options) == normalized_search:
                            # Found the original text that normalizes to our search
                            current_doc = (
                                current_doc[:original_pos] + operation.replace + current_doc[original_pos + length :]
                            )
                            found = True
                            break

                    if not found:
                        # Fallback: shouldn't happen if our logic is correct
                        match_details.append(
                            MatchDetail(
                                operation=operation,
                                matched=False,
                                line_number=line_number,
                                context=_get_context(normalized_doc, match_pos),
                                normalized_search=normalized_search,
                            )
                        )
                        all_matched = False
                        continue
                else:
                    # Match spans line content in unexpected way
                    match_details.append(
                        MatchDetail(
                            operation=operation,
                            matched=False,
                            line_number=line_number,
                            context=_get_context(normalized_doc, match_pos),
                            normalized_search=normalized_search,
                        )
                    )
                    all_matched = False
                    continue
            else:
                # Match spans multiple lines
                # This is more complex - for Phase 0, we try a simpler approach:
                # Search for text that, when normalized, matches our search
                found = False
                for start in range(len(current_doc)):
                    for length in range(len(normalized_search), len(current_doc) - start + 1):
                        candidate = current_doc[start : start + length]
                        if normalize(candidate, options) == normalized_search:
                            current_doc = current_doc[:start] + operation.replace + current_doc[start + length :]
                            found = True
                            break
                    if found:
                        break

                if not found:
                    match_details.append(
                        MatchDetail(
                            operation=operation,
                            matched=False,
                            line_number=line_number,
                            context=_get_context(normalized_doc, match_pos),
                            normalized_search=normalized_search,
                        )
                    )
                    all_matched = False
                    continue

        # Record successful match
        match_details.append(
            MatchDetail(
                operation=operation,
                matched=True,
                line_number=line_number,
                context=_get_context(normalized_doc, match_pos),
                normalized_search=normalized_search,
            )
        )

    return PatchResult(
        success=all_matched,
        original_text=document,
        patched_text=current_doc if all_matched else None,
        match_details=match_details,
        options_used=options,
    )
