#!/bin/bash
# Quick start script for AI Employee (Bronze Tier) - Unix/Mac/Linux
# This script starts the orchestrator in daemon mode

echo "============================================"
echo "AI Employee - Starting..."
echo "============================================"

# Check if virtual environment exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# Start orchestrator in daemon mode
python scripts/orchestrator.py --daemon --interval 30

echo ""
echo "Orchestrator stopped."
