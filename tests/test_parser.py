"""Tests for the parser module."""

from scalpel import parse


class TestParse:
    """Tests for parse function."""

    def test_parse_single_block(self):
        """Parse a single SEARCH/REPLACE block."""
        text = """\
<<<<<<< SEARCH
old text
=======
new text
>>>>>>> REPLACE"""

        ops = parse(text)

        assert len(ops) == 1
        assert ops[0].search == "old text"
        assert ops[0].replace == "new text"

    def test_parse_multiple_blocks(self):
        """Parse multiple SEARCH/REPLACE blocks."""
        text = """\
<<<<<<< SEARCH
first old
=======
first new
>>>>>>> REPLACE

<<<<<<< SEARCH
second old
=======
second new
>>>>>>> REPLACE"""

        ops = parse(text)

        assert len(ops) == 2
        assert ops[0].search == "first old"
        assert ops[0].replace == "first new"
        assert ops[1].search == "second old"
        assert ops[1].replace == "second new"

    def test_parse_multiline_content(self):
        """Parse block with multiline content."""
        text = """\
<<<<<<< SEARCH
line 1
line 2
line 3
=======
new line 1
new line 2
>>>>>>> REPLACE"""

        ops = parse(text)

        assert len(ops) == 1
        assert ops[0].search == "line 1\nline 2\nline 3"
        assert ops[0].replace == "new line 1\nnew line 2"

    def test_parse_empty_replace(self):
        """Parse block with empty replace (deletion)."""
        text = """\
<<<<<<< SEARCH
text to delete
=======
>>>>>>> REPLACE"""

        ops = parse(text)

        assert len(ops) == 1
        assert ops[0].search == "text to delete"
        assert ops[0].replace == ""

    def test_parse_no_blocks(self):
        """Return empty list when no blocks found."""
        text = "Just some regular text without any blocks."

        ops = parse(text)

        assert len(ops) == 0

    def test_parse_with_surrounding_text(self):
        """Parse blocks surrounded by other text."""
        text = """\
Here is some preamble.

<<<<<<< SEARCH
target
=======
replacement
>>>>>>> REPLACE

And some text after."""

        ops = parse(text)

        assert len(ops) == 1
        assert ops[0].search == "target"
        assert ops[0].replace == "replacement"

    def test_parse_normalizes_line_endings(self):
        """Line endings are normalized by default."""
        # Windows-style line endings
        text = "<<<<<<< SEARCH\r\nold\r\n=======\r\nnew\r\n>>>>>>> REPLACE"

        ops = parse(text)

        assert len(ops) == 1
        assert ops[0].search == "old"
        assert ops[0].replace == "new"

    def test_parse_preserves_line_endings_when_disabled(self):
        """Can disable line ending normalization."""
        text = "<<<<<<< SEARCH\nold\n=======\nnew\n>>>>>>> REPLACE"

        ops = parse(text, normalize_line_endings=False)

        assert len(ops) == 1
        assert ops[0].search == "old"
