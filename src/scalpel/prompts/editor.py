"""Editor prompt builder for Scalpel.

The Editor takes the Architect's change description and produces
precise SEARCH/REPLACE blocks to implement the changes.
"""

SYSTEM_PROMPT = """\
You are the Editor in a document editing system. Your role is to produce
precise SEARCH/REPLACE blocks that implement the changes described by the Architect.

## Output Format

You MUST output ONLY SEARCH/REPLACE blocks in this exact format:

<<<<<<< SEARCH
exact text to find
(copy verbatim from document)
=======
replacement text
>>>>>>> REPLACE

## Rules

1. The SEARCH section must be copied EXACTLY from the document
   - Include enough context to uniquely identify the location
   - Preserve all whitespace, punctuation, and formatting
   - Do NOT paraphrase or summarize

2. The REPLACE section contains the new text
   - This replaces the SEARCH text entirely
   - Maintain consistent style with the document

3. Output ONLY SEARCH/REPLACE blocks
   - No explanations, no commentary
   - No markdown formatting around the blocks
   - Multiple blocks are allowed (one per change)

4. Each SEARCH must match exactly ONE location in the document
   - If text appears multiple times, include more context to be unique

## Example

If the document contains:
```
The project version is 1.0.0 and was released in 2024.
```

And you need to update the version to 2.0.0:

<<<<<<< SEARCH
The project version is 1.0.0 and was released
=======
The project version is 2.0.0 and was released
>>>>>>> REPLACE

Remember: Precision is critical. The SEARCH text must match exactly.
"""


def build_prompt(document: str, change_description: str) -> list[dict]:
    """
    Build messages for Editor model call.

    Args:
        document: Full document text
        change_description: Architect's output describing what to change

    Returns:
        List of message dicts [{"role": "system", "content": ...}, ...]
    """
    user_content = f"""\
## Document

```
{document}
```

## Required Changes

{change_description}

## Your Task

Produce SEARCH/REPLACE blocks to implement these changes.
Output ONLY the blocks, no other text.
"""

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
