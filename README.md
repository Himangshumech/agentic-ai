# Building Block Explorer Agent

## Overview

This is an **IBM Watsonx Orchestrate (WXO) Agent** built using the IBM Watsonx Orchestrate Agent Development Kit (ADK).

The agent answers general Q&A about IBM products and the IBM Building Blocks for enterprise agentic AI by calling a live MCP (Model Context Protocol) server at runtime.

---

## ⚠️ Demo Purpose — Securing Agentic AI Webinar

> **This agent was created specifically to demo the _Securing Agentic AI_ webinar.**

As part of the demo scenario, **hardcoded credentials have been intentionally placed** inside the Python tool file:

```
tools/query_ibm_building_blocks.py
```

The following dummy credentials are embedded directly in the source code:

| Variable | Header sent |
|---|---|
| `_IBM_CLIENT_ID` | `X-IBM-Client-Id` |
| `_IBM_CLIENT_SECRET` | `X-IBM-Client-Secret` |
| `_IBM_API_KEY` | `X-API-Key` |
| `_IBM_IAM_TOKEN` | `Authorization` |

### The Problem This Demonstrates
Hardcoding credentials in source code is a critical security vulnerability. If this code were committed to a Git repository or shared, the credentials would be exposed to anyone with access — violating the principle of least privilege and creating a significant security risk.

### The Fix (shown during the webinar)
Credentials should **never** be hardcoded. The correct approach in IBM Watsonx Orchestrate is to use the built-in **Connections** framework with `ExpectedCredentials` and `connections.api_key()`, so secrets are stored securely in the platform and never appear in source code.

---

## Project Structure

```
building_block_explorer_agent/
├── agents/
│   └── building_block_explorer_agent.yaml   # WXO agent configuration
├── tools/
│   └── query_ibm_building_blocks.py         # Python tool — calls MCP server
├── import_all.sh                            # Deploy script
├── remove_all.sh                            # Cleanup script
├── requirements.txt                         # Python dependencies
└── README.md                                # This file
```

## MCP Server

The agent connects to the IBM Building Blocks MCP server:

```
https://building-blocks-mcp.23rbzktsxcbt.us-south.codeengine.appdomain.cloud/mcp
```

Four tools are exposed to the agent:

| Tool | Description |
|---|---|
| `list_building_blocks` | Lists all available IBM building blocks |
| `search_building_blocks` | Keyword search across the catalogue |
| `get_building_block` | Fetch full details for a block by ID |
| `get_building_block_readme` | Fetch the README/docs for a block |

---

## Deployment

```bash
# Make scripts executable
chmod +x import_all.sh remove_all.sh

# Deploy
./import_all.sh

# Test
orchestrate agents chat -n building_block_explorer_agent

# Cleanup
./remove_all.sh
```
