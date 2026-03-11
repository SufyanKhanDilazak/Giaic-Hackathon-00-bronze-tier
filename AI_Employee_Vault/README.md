# AI Employee - Bronze Tier (Qwen Edition)

> **Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

This is a complete implementation of the **Bronze Tier** from the Personal AI Employee Hackathon. It provides a foundational AI assistant that monitors files, processes tasks with **Qwen**, and maintains an audit trail.

---

## 📋 Quick Start

### 1. Setup (5 minutes)

**Windows:**
```batch
cd AI_Employee_Vault
scripts\setup.bat
```

**Mac/Linux:**
```bash
cd AI_Employee_Vault
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 2. Open in Obsidian

Open the `AI_Employee_Vault` folder as a vault in Obsidian.

### 3. Test the System

```bash
# Check status
python scripts/orchestrator.py --status

# Start the watcher
python scripts/orchestrator.py --daemon
```

### 4. Drop a File

Create a text file in the `Inbox/` folder and watch the magic happen!

### 5. Process with Qwen

When the orchestrator creates a prompt file, copy its content and paste to Qwen!

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AI EMPLOYEE (Bronze)                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐     ┌──────────────┐     ┌─────────────┐ │
│  │   WATCHER    │────▶│ ORCHESTRATOR │────▶│    QWEN     │ │
│  │  (File Sys)  │     │   (Python)   │     │  (Reasoning)│ │
│  └──────────────┘     └──────────────┘     └─────────────┘ │
│         │                   │                    │          │
│         ▼                   ▼                    ▼          │
│  ┌─────────────────────────────────────────────────────────┐│
│  │              OBSIDIAN VAULT (Memory)                    ││
│  │  Inbox → Needs_Action → In_Progress → Done             ││
│  │                    ↓                                    ││
│  │            Pending_Approval                             ││
│  └─────────────────────────────────────────────────────────┘│
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Folder Structure

```
AI_Employee_Vault/
├── Inbox/              # Drop files here for processing
├── Needs_Action/       # Items awaiting processing (auto-populated)
├── In_Progress/        # Items currently being worked on
├── Done/               # Completed items
├── Plans/              # Qwen-generated plans
├── Pending_Approval/   # Awaiting your decision
├── Approved/           # Approved actions (move here to execute)
├── Rejected/           # Declined actions
├── Logs/               # System and audit logs
├── Briefings/          # CEO briefings (future feature)
├── Invoices/           # Generated invoices (future feature)
├── Accounting/         # Financial records (future feature)
├── scripts/            # Python scripts
│   ├── filesystem_watcher.py
│   ├── orchestrator.py
│   ├── setup.bat
│   └── setup.sh
├── Dashboard.md        # Main status dashboard
├── Company_Handbook.md # Rules of engagement
├── Business_Goals.md   # Objectives and metrics
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🚀 Usage Guide

### Starting the System

**Option 1: One-time processing**
```bash
python scripts/orchestrator.py
```

**Option 2: Daemon mode (continuous)**
```bash
python scripts/orchestrator.py --daemon --interval 30
```

**Option 3: Just the watcher**
```bash
python scripts/filesystem_watcher.py
```

### Processing Workflow

1. **Drop a file** in `Inbox/` folder
2. **Watcher detects** the file and creates an action item in `Needs_Action/`
3. **Orchestrator runs** and generates a Qwen prompt in `Plans/`
4. **You read the prompt file:**
   ```cmd
   type Plans\qwen_prompt_*.md
   ```
5. **Copy the content and paste to Qwen**
6. **Qwen creates a plan** and gives you step-by-step instructions
7. **Follow Qwen's guidance** to complete tasks
8. **Move completed items to `Done/`**

### How to Use with Qwen

**When the orchestrator creates a prompt file:**

1. **Read the prompt:**
   ```cmd
   type Plans\qwen_prompt_*.md
   ```

2. **Copy the entire content**

3. **Paste to Qwen** with the message: "Process these tasks according to the Company Handbook"

4. **Qwen will:**
   - Analyze the tasks
   - Create a plan
   - Give you step-by-step instructions
   - Help you move files through the workflow

**Example Qwen prompt:**
> "I have tasks in my AI Employee vault. Here's the prompt file content: [paste content]. Please process these tasks and guide me through completing them."

---

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
VAULT_PATH=/path/to/AI_Employee_Vault
DRY_RUN=true
LOG_LEVEL=INFO
RALPH_MAX_ITERATIONS=10
```

### Claude Code Setup

The vault includes pre-configured Claude Code settings in `.claude/`:

- **mcp.json**: MCP server configuration
- **plugins/ralph-wiggum.py**: Persistence plugin for multi-step tasks

---

## 📊 Bronze Tier Deliverables

This implementation includes all Bronze Tier requirements:

| Requirement | Status | Location |
|-------------|--------|----------|
| Obsidian vault | ✅ | Root folder |
| Dashboard.md | ✅ | `Dashboard.md` |
| Company_Handbook.md | ✅ | `Company_Handbook.md` |
| File System Watcher | ✅ | `scripts/filesystem_watcher.py` |
| Claude Code integration | ✅ | `.claude/` folder |
| Basic folder structure | ✅ | All folders created |
| Agent Skills ready | ✅ | MCP configuration included |

---

## 🧪 Testing

### Test the Watcher

```bash
# Start watcher in test mode
python scripts/filesystem_watcher.py --once

# Create a test file
echo "Test content" > Inbox/test_file.txt

# Run orchestrator
python scripts/orchestrator.py --process
```

### Verify Installation

```bash
python scripts/orchestrator.py --status
```

Expected output:
```
==================================================
AI EMPLOYEE ORCHESTRATOR STATUS
==================================================

Vault: /path/to/AI_Employee_Vault

Folder Contents:
  Inbox:          0 files
  Needs Action:   0 files
  In Progress:    0 files
  Pending Approval: 0 files
  Approved:       0 files
  Done:           0 files

Watcher: Stopped
Last Check: 2026-01-07T...
==================================================
```

---

## 🔐 Security Notes

### Bronze Tier Security

- ✅ All data stays local
- ✅ No external API calls
- ✅ Audit logging enabled
- ✅ Human approval required for actions

### Best Practices

1. **Never commit `.env`** - Contains sensitive paths/settings
2. **Review logs regularly** - Check `Logs/` folder
3. **Start with DRY_RUN=true** - Test before enabling actions
4. **Use version control** - Track changes to handbook/goals

---

## 🐛 Troubleshooting

### Watcher not detecting files

1. Check the file is in `Inbox/` (not subfolder)
2. Ensure file doesn't start with `.`
3. Check logs: `cat Logs/watcher_*.log`

### Claude Code not found

```bash
# Install Claude Code
npm install -g @anthropic/claude-code

# Verify installation
claude --version
```

### Python dependencies missing

```bash
# Activate virtual environment
source venv/bin/activate  # Unix
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Orchestrator errors

1. Check vault path exists
2. Ensure all folders are created
3. Check logs: `cat Logs/orchestrator_*.log`

---

## 📈 Upgrading to Silver Tier

To add more features:

1. **Add Gmail Watcher** - Monitor email inbox
2. **Add MCP Email Server** - Send emails via Claude
3. **Add WhatsApp Watcher** - Monitor WhatsApp messages
4. **Add Scheduling** - cron jobs for daily briefings

---

## 📚 Documentation

- [[Dashboard]] - Main status view
- [[Company_Handbook]] - Rules and guidelines
- [[Business_Goals]] - Objectives and metrics

### External Resources

- [Claude Code Docs](https://docs.anthropic.com/claude-code/)
- [MCP Documentation](https://modelcontextprotocol.io/)
- [Obsidian Help](https://help.obsidian.md/)

---

## 🤝 Contributing

This is a hackathon project. Feel free to:

1. Fork and customize
2. Add new watchers
3. Improve orchestration logic
4. Share your enhancements

---

## 📄 License

This project is part of the Personal AI Employee Hackathon 2026.

---

*Built with ❤️ for the AI Employee Hackathon*
*Version: 0.1.0 (Bronze Tier)*
*Last Updated: 2026-01-07*
