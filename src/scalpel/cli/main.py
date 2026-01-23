"""Main CLI entry point for Scalpel."""

import argparse
import sys
from pathlib import Path

from scalpel import apply, colorize_diff, generate_diff, parse
from scalpel.cli import logger
from scalpel.cli.client import ModelClient, ModelError
from scalpel.cli.config import ConfigError, load_config
from scalpel.prompts import architect, editor


def create_backup(file_path: Path) -> Path:
    """Create a backup of the file."""
    backup_path = file_path.with_suffix(file_path.suffix + ".backup")
    backup_path.write_text(file_path.read_text(encoding="utf-8"), encoding="utf-8")
    return backup_path


def main(args: list[str] | None = None) -> int:
    """
    Main entry point for Scalpel CLI.

    Returns:
        Exit code: 0=success, 1=match failure, 2=model error, 3=parse error
    """
    # Parse arguments
    parser = argparse.ArgumentParser(
        prog="scalpel",
        description="Surgical document editing with LLM-generated SEARCH/REPLACE blocks",
    )
    parser.add_argument("file", type=Path, help="Path to document to edit")
    parser.add_argument("instruction", type=str, help="What changes to make")
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to config.yaml (default: ./config.yaml)",
    )
    parser.add_argument("--yes", "-y", action="store_true", help="Skip approval prompt")
    parser.add_argument(
        "--dry-run", action="store_true", help="Show diff but don't apply changes"
    )

    parsed = parser.parse_args(args)

    # Display banner
    logger.banner()

    # === LOADING ===
    logger.section("LOADING")

    # Load config
    try:
        config = load_config(parsed.config)
        logger.success(f"Config loaded (endpoint: {config.endpoint[:30]}...)")
    except ConfigError as e:
        logger.error(str(e))
        return 2

    # Load document
    file_path: Path = parsed.file
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        return 2

    document = file_path.read_text(encoding="utf-8")
    line_count = document.count("\n") + 1
    logger.success(f"Document loaded: {file_path.name} ({line_count} lines)")

    # Initialize model client
    try:
        client = ModelClient(config)
    except Exception as e:
        logger.error(f"Failed to initialize model client: {e}")
        return 2

    # === ARCHITECT PHASE ===
    logger.section("ARCHITECT PHASE")

    architect_messages = architect.build_prompt(document, parsed.instruction)
    logger.info("Sending document and instruction to Architect...")
    logger.debug(f"Instruction: {parsed.instruction}")

    try:
        architect_response = client.complete(architect_messages)
        logger.success("Architect response received")
        logger.debug("-" * 40)
        logger.debug(architect_response)
        logger.debug("-" * 40)
    except ModelError as e:
        logger.error(f"Architect model call failed: {e}")
        return 2

    # === EDITOR PHASE ===
    logger.section("EDITOR PHASE")

    editor_messages = editor.build_prompt(document, architect_response)
    logger.info("Sending document and change description to Editor...")

    try:
        editor_response = client.complete(editor_messages)
        logger.success("Editor response received")
        logger.debug("-" * 40)
        logger.debug(editor_response)
        logger.debug("-" * 40)
    except ModelError as e:
        logger.error(f"Editor model call failed: {e}")
        return 2

    # Parse SEARCH/REPLACE blocks
    operations = parse(editor_response)

    if not operations:
        logger.error("No valid SEARCH/REPLACE blocks found in Editor response")
        logger.debug("Raw response:")
        logger.debug(editor_response)
        return 3

    logger.success(f"Parsed {len(operations)} SEARCH/REPLACE block(s)")

    # === MATCHING ===
    logger.section("MATCHING")

    result = apply(document, operations)

    for i, detail in enumerate(result.match_details, 1):
        if detail.matched:
            logger.success(f"Block {i}: found at line {detail.line_number}")
        else:
            logger.error(f"Block {i}: NO MATCH")
            if detail.normalized_search:
                logger.debug(f"Searched for: {detail.normalized_search[:100]}...")

    if not result.success:
        logger.error(
            f"{len(result.failed_operations)} block(s) failed to match. No changes applied."
        )
        return 1

    # === PROPOSED CHANGES ===
    logger.section("PROPOSED CHANGES")

    assert result.patched_text is not None
    diff_text = generate_diff(
        document, result.patched_text, from_file=str(file_path), to_file=str(file_path)
    )

    if not diff_text.strip():
        logger.warning("No changes detected (document unchanged)")
        return 0

    print()
    print(colorize_diff(diff_text))
    print()

    # === APPROVAL ===
    if parsed.dry_run:
        logger.info("Dry run mode - no changes applied")
        return 0

    if not parsed.yes:
        try:
            response = input("Apply these changes? [y/N]: ").strip().lower()
            if response not in ("y", "yes"):
                logger.warning("Aborted. No changes made.")
                return 0
        except (EOFError, KeyboardInterrupt):
            print()
            logger.warning("Aborted. No changes made.")
            return 0

    # === APPLY ===
    logger.section("APPLYING")

    # Create backup
    backup_path = create_backup(file_path)
    logger.success(f"Created backup: {backup_path}")

    # Write changes
    file_path.write_text(result.patched_text, encoding="utf-8")
    logger.success(f"Changes applied to {file_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
