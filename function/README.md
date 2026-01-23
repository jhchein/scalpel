# Scalpel MCP Tool

Azure Functions-based MCP (Model Context Protocol) server that exposes Scalpel as a tool for AI agents.

## Overview

The `scalpel_edit` MCP tool allows AI agents and Copilot to surgically edit documents using the Architect-Editor pattern. Provide a document and natural language instruction, get back a patched document with a unified diff.

## Quick Start (Local)

### Prerequisites

- Python 3.12+
- [Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local) v4.x
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local storage emulator)
- Azure AI Foundry endpoint with deployed model

### Setup

1. **Create local.settings.json** from template:

   ```bash
   cp local.settings.json.example local.settings.json
   ```

   Then set your endpoint (copy from `config.yaml` or Azure portal):

   ```json
   {
     "Values": {
       "AZURE_AI_FOUNDRY_ENDPOINT": "https://<your-resource>.cognitiveservices.azure.com/openai/deployments/<your-deployment>"
     }
   }
   ```

2. **Start Azurite** (required for Azure Functions):

   ```bash
   docker run -p 10000:10000 -p 10001:10001 -p 10002:10002 \
       mcr.microsoft.com/azure-storage/azurite
   ```

3. **Start the function**:

   ```bash
   cd function
   func start
   ```

   You should see:

   ```
   MCP server endpoint: http://localhost:7071/runtime/webhooks/mcp
   MCP server legacy SSE endpoint: http://localhost:7071/runtime/webhooks/mcp/sse

   Functions:
           scalpel_edit: mcpToolTrigger
   ```

## Using with VS Code (Copilot Agent Mode)

The repo includes `.vscode/mcp.json` for connecting VS Code to the local MCP server.

### Connect

1. Start the function locally (see above)
2. Open VS Code command palette → **MCP: List Servers**
3. Start the `scalpel-local` server
4. In Copilot chat (Agent mode), you can now use the tool

### Demo

In Copilot agent mode, try:

```
Edit this document to fix the typo in "revolutoinary":

# Product Spec

This is a revolutoinary new product.
```

Copilot will call `scalpel_edit` and show you the diff:

```diff
-This is a revolutoinary new product.
+This is a revolutionary new product.
```

## Tool Interface

### Input

| Parameter     | Type   | Required | Description                            |
| ------------- | ------ | -------- | -------------------------------------- |
| `document`    | string | ✅       | Full document content (max 2000 lines) |
| `instruction` | string | ✅       | Natural language edit instruction      |
| `file_hint`   | string | ❌       | Filename for diff display              |

### Output

```json
{
  "success": true,
  "patched_document": "...",
  "diff": "--- file.md\n+++ file.md\n@@ ...",
  "summary": "Applied 1 edit(s) successfully.",
  "blocks_found": 1,
  "blocks_matched": 1
}
```

## Deploy to Azure

### Prerequisites

- [Azure Developer CLI](https://aka.ms/azd)
- Azure subscription with Contributor access

### Deploy

```bash
# Login
az login
azd auth login

# Create environment and configure (one-time setup)
azd env new scalpel-dev
cp .env.example .azure/scalpel-dev/.env
# Edit .azure/scalpel-dev/.env with your values

# Provision and deploy
azd up
```

On first run, azd will prompt for:

- **Azure subscription** - Select your subscription
- **Azure location** - e.g., `eastus2`

The post-provision hook displays:

- MCP endpoint URL
- Managed identity principal ID
- RBAC status (configured automatically if `AI_SERVICES_RESOURCE_ID` was set)

### Configuration Options

All configuration is in `.azure/<env-name>/.env`:

| Variable                       | Required | Description                                 |
| ------------------------------ | -------- | ------------------------------------------- |
| `AZURE_AI_FOUNDRY_ENDPOINT`    | ✅       | Azure AI Foundry endpoint URL               |
| `AI_SERVICES_RESOURCE_ID`      | ❌       | For automatic RBAC setup                    |
| `AZURE_LOCATION`               | ❌       | Deployment region (prompted if not set)     |
| `AZURE_AI_FOUNDRY_API_VERSION` | ❌       | API version (default: `2025-04-01-preview`) |
| `SCALPEL_MAX_LINES`            | ❌       | Max document lines (default: `2000`)        |

### Manual RBAC (if not using AI_SERVICES_RESOURCE_ID)

```bash
az role assignment create \
  --role "Cognitive Services OpenAI User" \
  --assignee <managedIdentityPrincipalId> \
  --scope <your-ai-services-resource-id>
```

### MCP Endpoint Authentication

The MCP endpoint uses the `mcp_extension` system key by default. For production, configure [built-in authentication](https://learn.microsoft.com/azure/app-service/overview-authentication-authorization) with Microsoft Entra ID:

```bash
# Enable Entra auth (recommended for production)
az webapp auth microsoft update \
  --name <functionAppName> \
  --resource-group <rg> \
  --client-id <your-app-registration-client-id> \
  --issuer https://login.microsoftonline.com/<tenant-id>/v2.0
```

For AI Foundry Agent Service, use managed identity authentication as described in the [MCP tutorial](https://learn.microsoft.com/azure/azure-functions/functions-mcp-tutorial).

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Agent     │────▶│  scalpel_edit    │────▶│  Azure AI       │
│  (Copilot)  │     │  MCP Tool        │     │  Foundry        │
└─────────────┘     └──────────────────┘     └─────────────────┘
                           │
                    ┌──────┴──────┐
                    ▼             ▼
              ┌──────────┐  ┌──────────┐
              │ Architect│  │  Editor  │
              │  Prompt  │  │  Prompt  │
              └──────────┘  └──────────┘
                    │             │
                    ▼             ▼
              ┌──────────────────────┐
              │   Scalpel Core       │
              │  (parse + apply)     │
              └──────────────────────┘
```

## Troubleshooting

### "AZURE_AI_FOUNDRY_ENDPOINT environment variable not set"

Set the endpoint in `local.settings.json` or run `setup-local.ps1`.

### "Document exceeds maximum size"

The tool enforces a 2000 line limit. For larger documents, consider chunking or using storage-based approach (future feature).

### Connection refused on localhost:7071

Ensure `func start` is running and Azurite is started.
