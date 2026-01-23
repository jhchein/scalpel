# SurgicalEdit

A demonstration of how to surgically and atomically update Markdown and code documents using LLMs.

## Overview

SurgicalEdit shows how to build an LLM-powered tool that makes precise, atomic edits to documents—without breaking things or rewriting unnecessarily. It uses a two-phase **Architect-Editor** pattern:

1. **Architect**: Reasons about _what_ needs to change (natural language)
2. **Editor**: Produces precise _SEARCH/REPLACE_ blocks for each change

This separation improves reliability by limiting the Editor's scope to formatting edits, not deciding what to edit.

## Quick Start

### Prerequisites

- Python 3.13+
- Azure AI Foundry resource with a deployed model (e.g., GPT-5.1)
- Azure RBAC access to the model endpoint

### Setup

```bash
# Clone and install
git clone <repo-url>
cd surgical-edit
pip install -e .

# Configure endpoint
cp config.example.yaml config.yaml
# Edit config.yaml with your Azure AI Foundry endpoint
```

### Usage

```bash
python -m surgical_edit <file> "<instruction>"
```

**Example:**

```bash
python -m surgical_edit samples/product_spec.md "Fix the typo in the introduction and update the version to 2.0"
```

The tool will:

1. Show what the Architect identified as needing change
2. Show the Editor's SEARCH/REPLACE blocks
3. Display a colorized diff of proposed changes
4. Ask for approval before applying

## How It Works

### The SEARCH/REPLACE Format

The Editor produces blocks in Git-style conflict marker format:

```
<<<<<<< SEARCH
exact text to find
multiple lines allowed
=======
replacement text
also multiple lines
>>>>>>> REPLACE
```

This format:

- Forces the model to quote exact text (reduces over-editing)
- Is familiar to developers (matches Git conflict markers)
- Is token-efficient (only changed sections, not full rewrites)

### The Architect-Editor Split

**Why two phases?**

Research shows that asking an LLM to both _reason about_ changes and _format them precisely_ in a single call leads to more errors. By splitting:

- **Architect** focuses on understanding the instruction and identifying what to change
- **Editor** focuses narrowly on producing syntactically correct edit blocks

This mirrors how human code review works: one person identifies issues, another implements fixes.

### Matching and Application

Phase 0 uses **exact string matching**. The SEARCH text must appear verbatim in the document. If it doesn't match:

- The tool logs which blocks failed
- Shows what was expected vs. what exists
- Exits without making changes

Future phases will add flexible matching (whitespace-agnostic, fuzzy).

## Project Structure

```
surgical-edit/
├── src/surgical_edit/
│   ├── main.py             # CLI entry point
│   ├── client.py           # Azure AI Foundry client
│   ├── parser.py           # SEARCH/REPLACE parser
│   ├── patcher.py          # Apply edits to document
│   ├── diff.py             # Colorized diff display
│   ├── logger.py           # Console logging
│   ├── config.py           # Config loader
│   └── prompts/
│       ├── architect.py    # Architect prompt
│       └── editor.py       # Editor prompt
├── samples/
│   └── product_spec.md     # Test document
├── config.example.yaml     # Config template
└── docs/
    ├── decisions/          # Decision records
    └── research/           # Background research
```

## Configuration

Create `config.yaml` from the template:

```yaml
# Azure AI Foundry endpoint
endpoint: "https://<your-resource>.services.ai.azure.com"
deployment: "gpt-51"

# Model parameters
temperature: 0.2 # Low for precise edits
max_tokens: 4096
```

Authentication uses Azure RBAC via `DefaultAzureCredential`. Ensure you're logged in:

```bash
az login
```

## Roadmap

### Phase 0 (Current)

- Single-file editing
- Exact string matching
- CLI with approval flow
- Colorized logging

### Phase 1: Robustness

- Flexible matching (whitespace, fuzzy)
- Feedback loop on match failure
- Multi-file editing

### Phase 2: Agent Service

- Azure AI Foundry Agent Service integration
- Architect as stateful agent
- Editor as MCP tool
- Azure Storage support

### Phase 3: Production

- VNet isolation
- Infrastructure as code
- Azure Developer CLI integration

## Documentation

- [Phase 0 Design Decisions](docs/decisions/2026-01-22%20-%20Phase%200%20Design%20Decisions.md)
- [Phase 0 Architecture](docs/decisions/2026-01-22%20-%20Phase%200%20Architecture.md)
- [Research: Implementing AI Agents for In-Place Document Editing](docs/research/2026-01-22%20-%20Implementing%20AI%20Agents%20for%20In‑Place%20Document%20Editing.md)
- [Research: Structural Paradigms for Surgical Document Updates](docs/research/Structural%20Paradigms%20for%20Surgical%20Document%20Updates%20in%20Agentic%20Large%20Language%20Model%20Systems.md)

## License

TBD
