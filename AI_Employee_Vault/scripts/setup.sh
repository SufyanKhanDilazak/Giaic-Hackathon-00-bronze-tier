#!/bin/bash
# Setup script for AI Employee (Bronze Tier) - Unix/Mac/Linux
# Run this script to set up the environment

set -e

echo "============================================"
echo "AI Employee - Bronze Tier Setup"
echo "============================================"
echo ""

# Check Python installation
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "ERROR: Python not found. Please install Python 3.8+"
    exit 1
fi

echo "[OK] Python found: $($PYTHON --version)"

# Check Claude Code installation
if command -v claude &> /dev/null; then
    echo "[OK] Claude Code found: $(claude --version 2>&1 | head -1)"
else
    echo "WARNING: Claude Code not found."
    echo "  Install with: npm install -g @anthropic/claude-code"
fi

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON -m venv venv
    echo "[OK] Virtual environment created"
else
    echo "[OK] Virtual environment already exists"
fi

# Activate and install dependencies
echo "Installing Python dependencies..."
source venv/bin/activate
pip install -r requirements.txt
echo "[OK] Dependencies installed"

# Copy .env.example to .env if not exists
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "[OK] Created .env file - please edit with your settings"
else
    echo "[OK] .env file already exists"
fi

# Check Node.js for MCP servers
if command -v node &> /dev/null; then
    echo "[OK] Node.js found: $(node --version)"
    echo "Installing MCP filesystem server..."
    npx -y @modelcontextprotocol/server-filesystem --help > /dev/null 2>&1
    echo "[OK] MCP server ready"
else
    echo "WARNING: Node.js not found."
    echo "  Install from nodejs.org for MCP server support"
fi

echo ""
echo "============================================"
echo "Setup Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your settings"
echo "2. Open this vault in Obsidian"
echo "3. Run: python scripts/orchestrator.py --status"
echo "4. Drop files in Inbox/ folder to test"
echo ""
echo "For more help, see README.md"
echo "============================================"
