# Personal AI Employee Hackathon - Project Context

## Directory Overview

This directory contains resources and documentation for building a **Personal AI Employee** (Digital FTE - Full-Time Equivalent) using Claude Code, Obsidian, and MCP (Model Context Protocol) servers. The project is part of a hackathon initiative to create autonomous AI agents that manage personal and business affairs 24/7.

## Key Files

| File | Purpose |
|------|---------|
| `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md` | Comprehensive hackathon guide and architectural blueprint (~1200 lines) |
| `skills-lock.json` | Tracks installed Qwen skills (currently: browsing-with-playwright) |
| `QWEN.md` | This context file for AI assistant interactions |
| `.qwen/skills/` | Installed skill configurations and scripts |

## Project Architecture

The AI Employee follows a **Perception → Reasoning → Action** architecture:

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   PERCEPTION    │     │   REASONING     │     │     ACTION      │
│   (Watchers)    │────▶│  (Claude Code)  │────▶│   (MCP Servers) │
│ - Gmail         │     │ - Read/Think    │     │ - Email         │
│ - WhatsApp      │     │ - Plan          │     │ - Browser       │
│ - File System   │     │ - Write         │     │ - Payments      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (Memory/GUI)                  │
│  /Needs_Action/  /Plans/  /Done/  /Pending_Approval/  /Logs/   │
└─────────────────────────────────────────────────────────────────┘
```

## Core Concepts

### Watchers (Perception Layer)
Lightweight Python scripts that run continuously to monitor:
- **Gmail Watcher**: Detects new emails matching criteria
- **WhatsApp Watcher**: Uses Playwright to monitor WhatsApp Web
- **File System Watcher**: Watches drop folders for new files

### Ralph Wiggum Loop (Persistence Pattern)
A Stop hook pattern that keeps Claude Code iterating until multi-step tasks are complete by re-injecting prompts when the agent tries to exit prematurely.

### Human-in-the-Loop (HITL)
For sensitive actions (payments, emails to new contacts), Claude writes approval request files to `/Pending_Approval/`. The human moves files to `/Approved/` to proceed.

### MCP Servers (Action Layer)
Model Context Protocol servers provide capabilities:
- `filesystem` - Built-in file operations
- `email-mcp` - Send/draft emails
- `browser-mcp` - Web automation via Playwright
- `calendar-mcp` - Schedule events

## Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Reasoning Engine | Claude Code | Primary AI logic |
| Memory/GUI | Obsidian | Local Markdown dashboard |
| Watchers | Python 3.13+ | Background monitoring |
| Browser Automation | Playwright MCP | Web interaction |
| External APIs | MCP Servers | Gmail, WhatsApp, Banking |
| Orchestration | Python/Node.js | Scheduling and process management |

## Installed Skills

### browsing-with-playwright
Browser automation skill for:
- Website navigation
- Form filling and submission
- Data extraction
- Screenshots and UI testing

**Server Management:**
```bash
# Start
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Stop
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh

# Verify
python3 .qwen/skills/browsing-with-playwright/scripts/verify.py
```

## Hackathon Tiers

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12 hrs | Obsidian vault, 1 watcher, basic Claude integration |
| **Silver** | 20-30 hrs | Multiple watchers, MCP servers, HITL workflow |
| **Gold** | 40+ hrs | Full integration, Odoo ERP, accounting audit, Ralph Wiggum loop |
| **Platinum** | 60+ hrs | Cloud deployment, 24/7 operation, multi-agent delegation |

## Key Workflows

### End-to-End Example: Invoice Request
1. **Detection**: WhatsApp Watcher saves message to `/Needs_Action/`
2. **Reasoning**: Claude reads, creates `Plan.md` with steps
3. **Approval**: Claude writes approval request for email send
4. **Action**: Human approves → MCP sends email
5. **Completion**: Files moved to `/Done/`, Dashboard updated

### Monday Morning CEO Briefing
Scheduled weekly audit where Claude:
- Summarizes revenue from bank transactions
- Identifies bottlenecks from completed tasks
- Flags unused subscriptions for review
- Generates proactive suggestions

## Security Principles

- **Local-first**: Sensitive data stays on your machine
- **Credential isolation**: Use `.env` files (never commit), secrets managers
- **Dry-run mode**: All actions support `--dry-run` for testing
- **Audit logging**: Every action logged to `/Logs/YYYY-MM-DD.json`
- **Permission boundaries**: Auto-approve only low-risk actions

## Common Commands

```bash
# Check Claude Code version
claude --version

# Start Playwright MCP server
npx @playwright/mcp@latest --port 8808 --shared-browser-context

# Process needs action folder
claude "Check /Needs_Action and create plans for pending items"

# Start watcher with PM2 (auto-restart)
pm2 start gmail_watcher.py --interpreter python3
```

## Folder Structure Convention

```
Vault/
├── Inbox/              # Raw incoming items
├── Needs_Action/       # Items awaiting processing
├── Plans/              # Claude-generated plans
├── Pending_Approval/   # Awaiting human decision
├── Approved/           # Approved actions ready to execute
├── Rejected/           # Declined actions
├── Done/               # Completed items
├── Logs/               # Audit logs by date
├── Dashboard.md        # Real-time status summary
├── Company_Handbook.md # Rules of engagement
└── Business_Goals.md   # Objectives and metrics
```

## Learning Resources

- **Claude Code Fundamentals**: [agentfactory.panaversity.org/docs/AI-Tool-Landscape/claude-code-features-and-workflows](https://agentfactory.panaversity.org/docs/AI-Tool-Landscape/claude-code-features-and-workflows)
- **MCP Quickstart**: [modelcontextprotocol.io/quickstart](https://modelcontextprotocol.io/quickstart)
- **Playwright Docs**: [playwright.dev/python](https://playwright.dev/python)
- **Obsidian Help**: [help.obsidian.md](https://help.obsidian.md)

## Weekly Research Meetings

- **When**: Wednesdays at 10:00 PM PKT
- **Zoom**: [us06web.zoom.us/j/87188707642](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)
- **YouTube**: [@panaversity](https://www.youtube.com/@panaversity)

## Troubleshooting Quick Reference

| Issue | Solution |
|-------|----------|
| Claude not reading vault | Run from vault directory or use `--cwd` flag |
| Watcher stops overnight | Use PM2/supervisord for process management |
| Gmail API 403 | Enable API in Google Cloud Console, check OAuth |
| MCP won't connect | Verify server running, check absolute paths in config |
| Playwright refs stale | Run `browser_snapshot` to get current element refs |
