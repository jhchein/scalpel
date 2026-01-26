# Scalpel

Surgical document editing via MCP. Give any AI agent the ability to make precise, atomic edits to documents using SEARCH/REPLACE blocks.

**Powered by Azure AI Foundry** · Deployable to any MCP-compatible agent (GitHub Copilot, Azure AI Agent Service, custom agents)

## What It Does

Scalpel is an MCP tool that applies surgical edits to documents. You provide:

- A document (Markdown, code, config files, etc.)
- A natural language instruction ("fix the typo", "add a feature to the list")

Scalpel returns:

- The patched document
- A unified diff showing exactly what changed

```
User: "Add dark mode to the features list"

<<<<<<< SEARCH
## Features
- User authentication
- Dashboard view
=======
## Features
- User authentication
- Dashboard view
- Dark mode
>>>>>>> REPLACE
```

The SEARCH/REPLACE format forces the model to quote exact text, which reduces over-editing compared to full document rewrites.

## Quick Start

### Deploy to Azure (Recommended)

```bash
# Clone
git clone https://github.com/jhchein/scalpel.git
cd scalpel

# Set your Azure AI Foundry endpoint
azd env set AZURE_AI_FOUNDRY_ENDPOINT "https://<resource>.cognitiveservices.azure.com/openai/deployments/<deployment>"

# Optional: Auto-configure RBAC for AI Services (if in different resource group)
azd env set AI_SERVICES_RESOURCE_ID "/subscriptions/.../providers/Microsoft.CognitiveServices/accounts/..."
azd env set AI_SERVICES_RESOURCE_GROUP "<resource-group-name>"

# Deploy
azd up
```

Then add to VS Code (`.vscode/mcp.json`):

```json
{
  "servers": {
    "scalpel": {
      "type": "http",
      "url": "https://<your-function-app>.azurewebsites.net/runtime/webhooks/mcp/sse",
      "headers": {
        "x-functions-key": "<your-mcp-extension-key>"
      }
    }
  }
}
```

Get the key from Azure Portal → Function App → App Keys → `mcp_extension`.

### Run Locally

```bash
cd function
cp local.settings.json.example local.settings.json
# Edit local.settings.json with your endpoint

func start
```

VS Code will auto-discover via `.vscode/mcp.json` (scalpel-local).

## Usage

Scalpel works with any MCP-compatible agent:

- **GitHub Copilot** (VS Code agent mode)
- **Azure AI Agent Service** (attach as MCP tool)
- **Custom agents** (any MCP client)

### Example: GitHub Copilot

```
@workspace Edit this document to add a "Security" section after "Overview":

# Product Spec
## Overview
This document describes...
## Features
...
```

Copilot calls Scalpel to generate and apply the edit.

### Example: Azure AI Agent Service

Attach the MCP endpoint as a tool in your agent configuration. The agent can then invoke `scalpel_edit` with a document and instruction.

## How It Works

Scalpel uses a two-phase prompting strategy internally:

1. **Architect phase**: Reasons about what needs to change
2. **Editor phase**: Produces precise SEARCH/REPLACE blocks

This separation improves reliability—the editor's only job is formatting, not deciding what to edit.

### The SEARCH/REPLACE Format

```
<<<<<<< SEARCH
exact text to find
multiple lines allowed
=======
replacement text
also multiple lines
>>>>>>> REPLACE
```

- Familiar to developers (Git conflict marker style)
- Forces exact text quoting (reduces hallucination)
- Token-efficient (only changed sections)

### Matching

Currently uses **exact string matching**. The SEARCH text must appear verbatim. If no match is found, the edit fails gracefully with diagnostics.

## Standalone CLI

For local testing without MCP:

```bash
# Install
uv sync --extra cli
cp config.example.yaml config.yaml
# Edit config.yaml with your endpoint

# Run
uv run python -m scalpel samples/product_spec.md "Add a requirement for dark mode"
```

Options: `--dry-run`, `--yes`, `--config <path>`

## Infrastructure

Deploys to **Azure Functions Flex Consumption** (Linux, Python 3.12):

- Identity-based storage authentication (no connection strings)
- System-assigned Managed Identity for Azure AI Foundry
- Cross-resource-group RBAC via Bicep module

See [function/README.md](function/README.md) for detailed setup.

## Project Layout

```
scalpel/
├── function/           # MCP server (Azure Functions)
├── src/scalpel/        # Core library (parser, patcher, prompts)
├── infra/              # Bicep infrastructure
├── scripts/            # Build and setup scripts
└── azure.yaml          # azd deployment config
```

## License

TBD

## License

TBD
