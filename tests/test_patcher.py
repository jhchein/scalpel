"""Tests for the patcher module."""

from scalpel import EditOperation, MatchOptions, apply, normalize


class TestApply:
    """Tests for apply function."""

    def test_apply_single_operation(self):
        """Apply a single edit operation."""
        document = "Hello old world!"
        ops = [EditOperation(search="old", replace="new")]

        result = apply(document, ops)

        assert result.success is True
        assert result.patched_text == "Hello new world!"
        assert len(result.match_details) == 1
        assert result.match_details[0].matched is True

    def test_apply_multiple_operations(self):
        """Apply multiple edit operations in sequence."""
        document = "The cat sat on the mat."
        ops = [
            EditOperation(search="cat", replace="dog"),
            EditOperation(search="mat", replace="rug"),
        ]

        result = apply(document, ops)

        assert result.success is True
        assert result.patched_text == "The dog sat on the rug."

    def test_apply_multiline_operation(self):
        """Apply operation spanning multiple lines."""
        document = """\
# Header

Old paragraph
with multiple lines.

Footer"""
        ops = [
            EditOperation(
                search="Old paragraph\nwith multiple lines.",
                replace="New single line.",
            )
        ]

        result = apply(document, ops)

        assert result.success is True
        assert "New single line." in result.patched_text
        assert "Old paragraph" not in result.patched_text

    def test_apply_no_match_fails(self):
        """Fail when search text not found."""
        document = "Hello world!"
        ops = [EditOperation(search="goodbye", replace="hello")]

        result = apply(document, ops)

        assert result.success is False
        assert result.patched_text is None
        assert len(result.failed_operations) == 1

    def test_apply_partial_match_fails(self):
        """All operations must match for success."""
        document = "Hello world, hello again!"
        ops = [
            EditOperation(search="world", replace="universe"),
            EditOperation(search="nonexistent", replace="replacement"),
        ]

        result = apply(document, ops)

        assert result.success is False
        assert result.patched_text is None
        # First op matched, second failed
        assert result.match_details[0].matched is True
        assert result.match_details[1].matched is False

    def test_apply_empty_replace_deletes(self):
        """Empty replacement deletes the search text."""
        document = "Remove this word from text."
        ops = [EditOperation(search="this word ", replace="")]

        result = apply(document, ops)

        assert result.success is True
        assert result.patched_text == "Remove from text."


class TestNormalize:
    """Tests for normalize function."""

    def test_normalize_line_endings_crlf(self):
        """Convert Windows line endings to Unix."""
        text = "line1\r\nline2\r\nline3"
        options = MatchOptions(normalize_line_endings=True)

        result = normalize(text, options)

        assert result == "line1\nline2\nline3"
        assert "\r" not in result

    def test_normalize_line_endings_cr(self):
        """Convert old Mac line endings to Unix."""
        text = "line1\rline2\rline3"
        options = MatchOptions(normalize_line_endings=True)

        result = normalize(text, options)

        assert result == "line1\nline2\nline3"

    def test_normalize_trailing_whitespace(self):
        """Strip trailing whitespace from each line."""
        text = "line1   \nline2\t\nline3"
        options = MatchOptions(normalize_trailing_whitespace=True)

        result = normalize(text, options)

        assert result == "line1\nline2\nline3"

    def test_normalize_tabs_to_spaces(self):
        """Convert tabs to specified number of spaces."""
        text = "\tindented\n\t\tdouble"
        options = MatchOptions(normalize_tabs_to_spaces=4)

        result = normalize(text, options)

        assert result == "    indented\n        double"

    def test_normalize_tabs_none_preserves(self):
        """Tabs preserved when conversion disabled."""
        text = "\tindented"
        options = MatchOptions(normalize_tabs_to_spaces=None)

        result = normalize(text, options)

        assert result == "\tindented"


class TestApplyWithNormalization:
    """Tests for apply with normalization options."""

    def test_apply_matches_despite_line_endings(self):
        """Match succeeds despite different line endings."""
        # Document has CRLF
        document = "Line one\r\nLine two\r\nLine three"
        # Search has LF
        ops = [EditOperation(search="Line two", replace="Line 2")]

        result = apply(document, ops)

        assert result.success is True
        # Result should have the replacement
        assert "Line 2" in result.patched_text

    def test_apply_matches_despite_trailing_whitespace(self):
        """Match succeeds despite trailing whitespace differences."""
        # Document has trailing spaces
        document = "Hello world   \nNext line"
        # Search has no trailing spaces
        ops = [EditOperation(search="Hello world", replace="Hello universe")]

        result = apply(document, ops)

        assert result.success is True
        assert "Hello universe" in result.patched_text
