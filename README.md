# Scalpel

Surgical document editing with LLM-generated SEARCH/REPLACE blocks.

## Overview

Scalpel is a Python library and CLI demo for making precise, atomic edits to documents using LLMs. It uses a two-phase **Architect-Editor** pattern:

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
# Clone and install with CLI dependencies
git clone <repo-url>
cd surgical-edit
uv sync --extra cli

# Configure endpoint
cp config.example.yaml config.yaml
# Edit config.yaml with your Azure AI Foundry endpoint

# Login to Azure (for RBAC auth)
az login --tenant <your-tenant-id>
```

### Usage

```bash
uv run python -m scalpel <file> "<instruction>"
```

**Example:**

```bash
uv run python -m scalpel samples/product_spec.md "Add a new requirement for dark mode support"
```

**Options:**

```bash
--dry-run    # Show diff but don't apply changes
--yes, -y    # Skip approval prompt
--config     # Path to config.yaml (default: ./config.yaml)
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
scalpel/
├── src/scalpel/
│   ├── __init__.py         # Public API exports
│   ├── models.py           # Data classes (EditOperation, PatchResult, etc.)
│   ├── parser.py           # SEARCH/REPLACE block parser
│   ├── patcher.py          # Apply edits with normalization
│   ├── diff.py             # Colorized diff display
│   ├── prompts/
│   │   ├── architect.py    # Architect prompt builder
│   │   └── editor.py       # Editor prompt builder
│   └── cli/
│       ├── main.py         # CLI entry point
│       ├── client.py       # Azure AI Foundry client
│       ├── config.py       # Config loader
│       └── logger.py       # Colorized console logging
├── samples/
│   └── product_spec.md     # Test document
├── tests/
│   ├── test_parser.py
│   └── test_patcher.py
├── config.example.yaml     # Config template
└── docs/
    ├── decisions/          # Decision records
    └── research/           # Background research
```

**Dependency Separation:**

- Core library (`scalpel`): No external dependencies
- CLI harness (`scalpel[cli]`): `azure-ai-inference`, `azure-identity`, `pyyaml`, `colorama`

## Configuration

Create `config.yaml` from the template:

```yaml
# Azure AI Foundry endpoint (includes deployment path)
# Get this from: AI Foundry portal > Your project > Deployments > Target URI
endpoint: "https://<your-resource>.cognitiveservices.azure.com/openai/deployments/<your-deployment>"

# API version for Azure OpenAI
api_version: "2024-05-01-preview"
```

Authentication uses Azure RBAC via `DefaultAzureCredential`. Ensure you're logged in:

```bash
az login --tenant <your-tenant-id>
```

## Roadmap

### Phase 0 ✅

- Single-file editing
- Exact string matching
- CLI with approval flow
- Colorized logging

### Phase 1 (Current): MCP Tool

- Azure Functions MCP server
- VS Code / Copilot integration
- `azd up` deployment
- Managed Identity auth

### Phase 2: Robustness

- Flexible matching (whitespace, fuzzy)
- Feedback loop on match failure
- Multi-file editing

### Phase 3: Agent Service

- Azure AI Foundry Agent Service integration
- Architect as stateful agent
- Azure Storage support for large documents

## MCP Tool (Phase 1)

Scalpel is available as an MCP tool for AI agents and GitHub Copilot.

### Quick Start (Local)

```bash
# Start the MCP server
cd function
func start
```

Then connect from VS Code:
1. Command palette → **MCP: List Servers**
2. Start `scalpel-local`
3. Use in Copilot agent mode

### Demo

In Copilot chat (agent mode):

```
Edit this document to fix the typo:

# Product Spec
This is a revolutoinary new product.
```

Result:

```diff
-This is a revolutoinary new product.
+This is a revolutionary new product.
```

See [function/README.md](function/README.md) for full setup and deployment instructions.

## Documentation

- [Phase 0 Design Decisions](docs/decisions/2026-01-22%20-%20Phase%200%20Design%20Decisions.md)
- [Phase 0 Architecture](docs/decisions/2026-01-22%20-%20Phase%200%20Architecture.md)
- [Phase 1 MCP Tool Architecture](docs/decisions/2026-01-23%20-%20Phase%201%20MCP%20Tool%20Architecture.md)
- [MCP Tool Setup & Deployment](function/README.md)
- [Research: Implementing AI Agents for In-Place Document Editing](docs/research/2026-01-22%20-%20Implementing%20AI%20Agents%20for%20In‑Place%20Document%20Editing.md)
- [Research: Structural Paradigms for Surgical Document Updates](docs/research/Structural%20Paradigms%20for%20Surgical%20Document%20Updates%20in%20Agentic%20Large%20Language%20Model%20Systems.md)

## License

TBD
