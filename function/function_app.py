"""Azure Functions MCP trigger entry point for Scalpel.

This module defines the scalpel_edit MCP tool that allows agents
to surgically edit documents using SEARCH/REPLACE blocks.
"""

import json
import logging

import azure.functions as func
from scalpel_tool import ScalpelEditInput, handle_scalpel_edit, output_to_json

# Create the Function App
app = func.FunctionApp()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# MCP tool properties schema
TOOL_PROPERTIES = json.dumps(
    [
        {
            "propertyName": "document",
            "propertyType": "string",
            "description": "The full document content to edit (max 2000 lines)",
        },
        {
            "propertyName": "instruction",
            "propertyType": "string",
            "description": "Natural language instruction describing what changes to make",
        },
        {
            "propertyName": "file_hint",
            "propertyType": "string",
            "description": "Optional filename for diff display (e.g., 'README.md')",
        },
    ]
)


@app.mcp_tool_trigger(
    arg_name="context",
    tool_name="scalpel_edit",
    description=(
        "Surgically edit a document using AI-generated SEARCH/REPLACE blocks. "
        "Provide the full document content and a natural language instruction. "
        "Returns the patched document with a unified diff. "
        "Documents must be under 2000 lines."
    ),
    tool_properties=TOOL_PROPERTIES,
)
def scalpel_edit(context: str) -> str:
    """
    MCP tool for surgical document editing.

    Args:
        context: JSON string containing MCP trigger context with 'arguments'

    Returns:
        JSON string with ScalpelEditOutput fields
    """
    logger.info("scalpel_edit triggered")

    try:
        # Parse MCP context
        ctx = json.loads(context)
        args = ctx.get("arguments", {})

        # Extract required parameters
        document = args.get("document")
        instruction = args.get("instruction")
        file_hint = args.get("file_hint")

        # Validate required fields
        if not document:
            return json.dumps(
                {
                    "success": False,
                    "patched_document": None,
                    "diff": "",
                    "summary": "Missing required parameter: document",
                    "blocks_found": 0,
                    "blocks_matched": 0,
                }
            )

        if not instruction:
            return json.dumps(
                {
                    "success": False,
                    "patched_document": None,
                    "diff": "",
                    "summary": "Missing required parameter: instruction",
                    "blocks_found": 0,
                    "blocks_matched": 0,
                }
            )

        # Create input and execute tool
        input_data = ScalpelEditInput(
            document=document,
            instruction=instruction,
            file_hint=file_hint,
        )

        output = handle_scalpel_edit(input_data)
        return output_to_json(output)

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse context: {e}")
        return json.dumps(
            {
                "success": False,
                "patched_document": None,
                "diff": "",
                "summary": f"Invalid context JSON: {e}",
                "blocks_found": 0,
                "blocks_matched": 0,
            }
        )
    except Exception as e:
        logger.exception(f"Unexpected error in scalpel_edit: {e}")
        return json.dumps(
            {
                "success": False,
                "patched_document": None,
                "diff": "",
                "summary": f"Internal error: {e}",
                "blocks_found": 0,
                "blocks_matched": 0,
            }
        )
