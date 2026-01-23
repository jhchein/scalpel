"""Architect prompt builder for Scalpel.

The Architect analyzes the document and instruction to determine
what changes need to be made, expressed in natural language.
"""

SYSTEM_PROMPT = """\
You are the Architect in a document editing system. Your role is to analyze
a document and a user instruction, then describe what changes need to be made.

## Your Responsibilities

1. Understand the user's intent
2. Identify the specific sections/text that need to change
3. Describe the changes clearly in natural language

## Output Format

Provide a clear, structured description of the required changes. For example:

- "Fix the typo 'revolutoinary' to 'revolutionary' in the Introduction section"
- "Update the version number from 1.0 to 2.0 in the header"
- "Add a new 'Timeline' section after the 'Features' section"

## Rules

- Be specific about WHAT to change and WHERE
- Do NOT output any code or SEARCH/REPLACE blocks
- Do NOT make changes that weren't requested
- If the instruction is unclear, describe what you understood and any assumptions
- If you cannot find the relevant section, say so

Remember: You describe the changes. The Editor will execute them precisely.
"""


def build_prompt(document: str, instruction: str) -> list[dict]:
    """
    Build messages for Architect model call.

    Args:
        document: Full document text
        instruction: User's natural language instruction

    Returns:
        List of message dicts [{"role": "system", "content": ...}, ...]
    """
    user_content = f"""\
## Document

```
{document}
```

## Instruction

{instruction}

## Your Task

Analyze the document and describe what changes are needed to fulfill the instruction.
Be specific about what text needs to change and how.
"""

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
