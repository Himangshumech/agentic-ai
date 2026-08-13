#!/usr/bin/env bash
set -x

SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )

# ---------------------------------------------------------------------------
# Remove in reverse order: agent → tools → knowledge base
# ---------------------------------------------------------------------------

echo ">>> Removing agent..."
orchestrate agents remove -n building_block_explorer_agent -k native

echo ">>> Removing tools..."
orchestrate tools remove -n list_building_blocks
orchestrate tools remove -n search_building_blocks
orchestrate tools remove -n get_building_block
orchestrate tools remove -n get_building_block_readme

echo ">>> Cleanup complete."
