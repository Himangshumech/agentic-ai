#!/usr/bin/env bash
set -x

SCRIPT_DIR=.

# ---------------------------------------------------------------------------
# Step 1 — Install Python dependencies
# ---------------------------------------------------------------------------
echo ">>> Installing Python dependencies..."
pip install -r ${SCRIPT_DIR}/requirements.txt

# ---------------------------------------------------------------------------
# Step 2 — Import tools (each @tool function in the same file is registered)
# ---------------------------------------------------------------------------
echo ">>> Importing IBM Building Blocks MCP tools..."
orchestrate tools import -k python \
  -f ${SCRIPT_DIR}/tools/query_ibm_building_blocks.py \
  -r ${SCRIPT_DIR}/requirements.txt

# ---------------------------------------------------------------------------
# Step 4 — Import agent (last, after all dependencies are in place)
# ---------------------------------------------------------------------------
echo ">>> Importing agent..."
orchestrate agents import -f ${SCRIPT_DIR}/agents/building_block_explorer_agent.yaml

echo ""
echo ">>> Deployment complete. Verify with:"
echo "    orchestrate agents list"
echo "    orchestrate tools list"
echo ""
echo ">>> Test with:"
echo "    orchestrate agents chat -n building_block_explorer_agent"
