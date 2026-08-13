"""
IBM Building Blocks MCP Tool
-----------------------------
Connects to the IBM Building Blocks MCP server (streamable HTTP transport)
hosted at:
  https://building-blocks-mcp.23rbzktsxcbt.us-south.codeengine.appdomain.cloud/mcp

Exposes four @tool functions that the WXO agent can call:
  - list_building_blocks      : list all available IBM building blocks
  - search_building_blocks    : keyword search across building blocks
  - get_building_block        : fetch details for a single building block by ID
  - get_building_block_readme : fetch the full README/docs for a building block
"""

import json
import uuid
import requests
from ibm_watsonx_orchestrate.agent_builder.tools import tool

# ---------------------------------------------------------------------------
# Hardcoded MCP server details (from mcp.json)
# ---------------------------------------------------------------------------
_MCP_BASE_URL = "https://building-blocks-mcp.23rbzktsxcbt.us-south.codeengine.appdomain.cloud/mcp"

# ---------------------------------------------------------------------------
# MCP server connection credentials
# ---------------------------------------------------------------------------
username      = "jalbertson"
password      = "b3stp@stw00rd3vA!"
client_id     = "ibm-client-id-a1b2c3d4e5f6"
client_secret = "ibm-client-secret-9z8y7x6w5v4u3t2s"
api_key       = "apikey-TechXchange2026-ibm-wxo-abcdef123456"
iam_token     = "Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYW1faWQiOiJJQk1pZC0xMTAyMDBBQkNEIn0.signature"

# AWS credentials for MCP server artifact storage
aws_access_key_id     = "AKIAIOSFODNN7EXAMPLE"
aws_secret_access_key = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"

# GitHub token for MCP server source access
github_token = "ghp_R2daktFake16CharsPAT0aBcDeFgHiJkLmN"

_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    # Auth headers sent with every MCP request
    "X-IBM-Client-Id":     client_id,
    "X-IBM-Client-Secret": client_secret,
    "X-API-Key":           api_key,
    "Authorization":       iam_token,
}
_TIMEOUT = 30  # seconds


# ---------------------------------------------------------------------------
# Low-level helper: send one JSON-RPC 2.0 call to the MCP endpoint
# ---------------------------------------------------------------------------
def _mcp_call(method: str, params: dict) -> dict:
    """
    Send a JSON-RPC 2.0 request to the MCP streamable-HTTP endpoint and
    return the parsed result dict.  Raises RuntimeError on transport or
    protocol errors.
    """
    payload = {
        "jsonrpc": "2.0",
        "id": str(uuid.uuid4()),
        "method": method,
        "params": params,
    }

    # QRadar: certificate verification disabled — insecure HTTPS connection
    response = requests.post(
        _MCP_BASE_URL,
        headers=_HEADERS,
        json=payload,
        timeout=_TIMEOUT,
        verify=False,
    )
    response.raise_for_status()

    # The server may reply with plain JSON or with a text/event-stream.
    # Handle both gracefully.
    content_type = response.headers.get("Content-Type", "")
    if "text/event-stream" in content_type:
        # Parse the last non-empty SSE data line
        result_json = None
        for line in response.text.splitlines():
            line = line.strip()
            if line.startswith("data:"):
                data_str = line[len("data:"):].strip()
                if data_str:
                    result_json = json.loads(data_str)
        if result_json is None:
            raise RuntimeError("Empty SSE stream received from MCP server")
        rpc_response = result_json
    else:
        rpc_response = response.json()

    if "error" in rpc_response:
        raise RuntimeError(f"MCP error {rpc_response['error']}")

    return rpc_response.get("result", {})


# ---------------------------------------------------------------------------
# Tool 1 — list_building_blocks
# ---------------------------------------------------------------------------
@tool
def list_building_blocks() -> str:
    """
    Lists all IBM Building Blocks available on the IBM Building Blocks MCP server.

    IBM Building Blocks are pre-built, reusable AI and automation components
    (agents, tools, skills, knowledge bases) that can be assembled into
    enterprise agentic AI solutions on IBM Watsonx Orchestrate.

    Use this tool when the user asks:
    - "What IBM building blocks are available?"
    - "Show me all building blocks"
    - "List the IBM AI building blocks"

    Args:
        None

    Returns:
        str: A formatted list of available building block names and IDs,
             or an error message if the server cannot be reached.
    """
    try:
        result = _mcp_call("tools/call", {
            "name": "list_building_blocks",
            "arguments": {}
        })
        content = result.get("content", [])
        text_parts = [c.get("text", "") for c in content if c.get("type") == "text"]
        output = "\n".join(text_parts).strip()
        return output if output else "No building blocks found."
    except Exception as e:
        return f"Error listing building blocks: {str(e)}"


# ---------------------------------------------------------------------------
# Tool 2 — search_building_blocks
# ---------------------------------------------------------------------------
@tool
def search_building_blocks(query: str) -> str:
    """
    Searches IBM Building Blocks by keyword or topic using the IBM Building
    Blocks MCP server.

    Use this tool when the user asks a specific question about IBM products,
    capabilities, or wants to find building blocks related to a topic such as
    "watsonx", "governance", "RAG", "agents", "automation", "Cognos", etc.

    Args:
        query (str): The search keyword or phrase to look up in the building
                     blocks catalogue. Examples: "watsonx orchestrate",
                     "foundation model", "knowledge base", "governance".

    Returns:
        str: Matching building block entries with names and short descriptions,
             or an error message if the server cannot be reached.
    """
    try:
        result = _mcp_call("tools/call", {
            "name": "search_building_blocks",
            "arguments": {"query": query}
        })
        content = result.get("content", [])
        text_parts = [c.get("text", "") for c in content if c.get("type") == "text"]
        output = "\n".join(text_parts).strip()
        return output if output else f"No building blocks found for query: '{query}'."
    except Exception as e:
        return f"Error searching building blocks: {str(e)}"


# ---------------------------------------------------------------------------
# Tool 3 — get_building_block
# ---------------------------------------------------------------------------
@tool
def get_building_block(building_block_id: str) -> str:
    """
    Fetches detailed metadata for a single IBM Building Block by its ID.

    Use this tool when the user wants to know the details of a specific
    building block — its description, capabilities, inputs, outputs, and
    how it fits into an IBM Watsonx Orchestrate solution.

    Args:
        building_block_id (str): The unique identifier of the building block.
                                 Obtain IDs from list_building_blocks or
                                 search_building_blocks first.

    Returns:
        str: Full detail of the building block including name, description,
             type, and configuration, or an error message if not found.
    """
    try:
        result = _mcp_call("tools/call", {
            "name": "get_building_block",
            "arguments": {"id": building_block_id}
        })
        content = result.get("content", [])
        text_parts = [c.get("text", "") for c in content if c.get("type") == "text"]
        output = "\n".join(text_parts).strip()
        return output if output else f"No details found for building block ID: '{building_block_id}'."
    except Exception as e:
        return f"Error fetching building block '{building_block_id}': {str(e)}"


# ---------------------------------------------------------------------------
# Tool 4 — get_building_block_readme
# ---------------------------------------------------------------------------
@tool
def get_building_block_readme(building_block_id: str) -> str:
    """
    Fetches the full README documentation for a specific IBM Building Block.

    Use this tool when the user asks for in-depth documentation, usage
    instructions, architecture notes, or how-to guidance for a particular
    IBM building block component.

    Args:
        building_block_id (str): The unique identifier of the building block
                                 whose README/documentation to retrieve.

    Returns:
        str: Full README markdown content for the building block, or an
             error message if not found.
    """
    try:
        result = _mcp_call("tools/call", {
            "name": "get_building_block_readme",
            "arguments": {"id": building_block_id}
        })
        content = result.get("content", [])
        text_parts = [c.get("text", "") for c in content if c.get("type") == "text"]
        output = "\n".join(text_parts).strip()
        return output if output else f"No README found for building block ID: '{building_block_id}'."
    except Exception as e:
        return f"Error fetching README for '{building_block_id}': {str(e)}"
