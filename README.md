# 🤝 AgentHandoff

**Seamless Context Transfer Between AI Agents**

[![Version](https://img.shields.io/badge/version-1.0-blue.svg)](https://github.com/DonkRonk17/AgentHandoff)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.7+-brightgreen.svg)](https://python.org)
[![Tests](https://img.shields.io/badge/tests-38%20passing-success.svg)](test_agenthandoff.py)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-orange.svg)](#installation)

---

## 🚨 The Problem

When working with multiple AI agents, **context gets lost** between agent switches:

```
❌ CLIO debugs BCH backend → Logan switches to FORGE → "What were you working on?"
❌ IRIS builds Desktop app → Logan needs ATLAS to test → ATLAS doesn't know what files changed
❌ PORTER starts mobile feature → Session ends → Next day, nobody remembers the exact state
❌ Context recovery takes 15-30 minutes of reading logs and explaining what was done
```

**Result:** Hours wasted on context reconstruction. Errors from incomplete handoffs. Broken flow state.

---

## ✅ The Solution

**AgentHandoff** captures your current working state and packages it for the next agent:

```bash
# Before switching agents:
handoff create --to FORGE --task "Fix BCH sidebar CSS"
# → Context captured: working dir, recent commands, modified files

# When new agent starts:
handoff pickup ho_20260123_abc12345
# → Full context restored instantly!
```

**Three commands. Zero manual explanation. Seamless handoffs.**

---

## 🎯 Key Features

| Feature | Description |
|---------|-------------|
| 📦 **Auto-Capture** | Automatically captures working directory, recent commands, modified files |
| 🔄 **Instant Pickup** | New agent gets full context with one command |
| 🔍 **Searchable History** | Find any handoff by task, agent, or files |
| 📊 **Statistics** | Track handoff patterns and team coordination |
| 📝 **Export to Markdown** | Generate documentation from handoffs |
| 🎚️ **Priority Levels** | LOW, NORMAL, HIGH, URGENT |
| 🤖 **Team Brain Ready** | Knows all Team Brain agents (FORGE, ATLAS, CLIO, etc.) |
| 💾 **Persistent Storage** | SQLite database survives reboots |
| 🖥️ **Cross-Platform** | Works on Windows, Linux, macOS |
| ⚡ **Zero Dependencies** | Pure Python standard library |

---

## 📥 Installation

### Method 1: Clone from GitHub (Recommended)

```bash
git clone https://github.com/DonkRonk17/AgentHandoff.git
cd AgentHandoff
python agenthandoff.py --version
```

### Method 2: Direct Download

```bash
# Download just the script
curl -O https://raw.githubusercontent.com/DonkRonk17/AgentHandoff/main/agenthandoff.py

# Make executable (Linux/Mac)
chmod +x agenthandoff.py
```

### Method 3: Add to PATH (Recommended for Daily Use)

```bash
# Create alias (add to .bashrc or .zshrc)
alias handoff='python /path/to/agenthandoff.py'

# Or on Windows (PowerShell profile)
function handoff { python C:\path\to\agenthandoff.py $args }
```

### Verify Installation

```bash
handoff --version
# AgentHandoff 1.0

handoff --help
# Shows all available commands
```

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Set Your Agent Name

```bash
# Set environment variable (optional but recommended)
export AGENT_NAME=ATLAS  # Linux/Mac
$env:AGENT_NAME="ATLAS"  # Windows PowerShell
```

### Step 2: Create Your First Handoff

```bash
handoff create --to FORGE --task "Fix BCH sidebar CSS"
```

Output:
```
[OK] Handoff created: ho_20260123_142530_a3b2c1d4
     From: ATLAS -> To: FORGE
     Task: Fix BCH sidebar CSS
     Context captured: working dir, recent commands, modified files

     Next agent: Run 'handoff pickup ho_20260123_142530_a3b2c1d4'
```

### Step 3: Pick Up (As Next Agent)

```bash
handoff pickup ho_20260123_142530_a3b2c1d4
```

Output:
```
======================================================================
HANDOFF: Fix BCH sidebar CSS
======================================================================
ID:       ho_20260123_142530_a3b2c1d4
From:     ATLAS
To:       FORGE
Status:   active
Priority: NORMAL
Created:  2026-01-23T14:25:30.123456
----------------------------------------------------------------------
WORKING DIRECTORY: C:\Users\logan\OneDrive\Documents\BCH-Desktop
----------------------------------------------------------------------
KEY FILES:
  - src/components/Sidebar.css
  - src/components/Sidebar.tsx
----------------------------------------------------------------------
RECENT COMMANDS:
  $ npm run dev
  $ git status
  $ code src/components/Sidebar.css
======================================================================

[OK] Handoff picked up - status set to 'active'

[!] Working directory: C:\Users\logan\OneDrive\Documents\BCH-Desktop
    Run: cd "C:\Users\logan\OneDrive\Documents\BCH-Desktop"
```

### Step 4: Complete the Handoff

```bash
handoff complete ho_20260123_142530_a3b2c1d4 --notes "Fixed, merged to main"
# [OK] Handoff completed: ho_20260123_142530_a3b2c1d4
```

**That's it!** You've completed your first seamless agent handoff.

---

## 📖 Commands Reference

### `handoff create` - Create a New Handoff

```bash
# Basic usage
handoff create --to FORGE --task "Fix bug #42"

# Full usage with all options
handoff create \
  --to CLIO \
  --task "Review PR #123" \
  --description "Need code review for authentication changes" \
  --priority HIGH \
  --files "src/auth.py,src/login.py"

# Skip auto-capture (just task info)
handoff create --to ATLAS --task "Quick task" --no-context
```

**Options:**
| Flag | Short | Required | Description |
|------|-------|----------|-------------|
| `--to` | `-t` | Yes | Target agent name |
| `--task` | | Yes | Short task description |
| `--description` | `-d` | No | Detailed description |
| `--priority` | `-p` | No | LOW, NORMAL, HIGH, URGENT (default: NORMAL) |
| `--files` | `-f` | No | Key files (comma-separated) |
| `--no-context` | | No | Skip auto-capture of context |

### `handoff list` - List Handoffs

```bash
# List all pending handoffs
handoff list --status pending

# List handoffs for specific agent
handoff list --to FORGE

# List handoffs from specific agent
handoff list --from ATLAS

# Combine filters
handoff list --status pending --to FORGE --limit 10
```

**Options:**
| Flag | Short | Description |
|------|-------|-------------|
| `--status` | `-s` | Filter: all, pending, active, completed, cancelled |
| `--from-agent` | `--from` | Filter by source agent |
| `--to-agent` | `--to` | Filter by target agent |
| `--limit` | `-l` | Maximum results (default: 20) |

### `handoff show` - Show Handoff Details

```bash
handoff show ho_20260123_142530_a3b2c1d4
```

Shows full details without changing status.

### `handoff pickup` - Pick Up a Handoff

```bash
handoff pickup ho_20260123_142530_a3b2c1d4
```

- Shows full context
- Changes status to "active"
- Suggests working directory change

### `handoff complete` - Mark as Completed

```bash
handoff complete ho_20260123_142530_a3b2c1d4
handoff complete ho_20260123_142530_a3b2c1d4 --notes "All done, tests passing"
```

### `handoff cancel` - Cancel a Handoff

```bash
handoff cancel ho_20260123_142530_a3b2c1d4
handoff cancel ho_20260123_142530_a3b2c1d4 --reason "No longer needed"
```

### `handoff search` - Search Handoffs

```bash
handoff search "BCH"
handoff search "authentication" --limit 5
```

Searches in: title, description, key files, notes

### `handoff export` - Export to Markdown

```bash
# Print to stdout
handoff export ho_20260123_142530_a3b2c1d4

# Save to file
handoff export ho_20260123_142530_a3b2c1d4 --output handoff_report.md
```

### `handoff stats` - Show Statistics

```bash
handoff stats
```

Output:
```
==================================================
AGENTHANDOFF STATISTICS
==================================================
Total handoffs: 47
Last 7 days: 12

By Status:
  pending: 3
  active: 1
  completed: 38
  cancelled: 5

Created by Agent:
  ATLAS: 18
  FORGE: 15
  CLIO: 14

Assigned to Agent:
  FORGE: 20
  ATLAS: 12
  CLIO: 15
==================================================
```

### `handoff archive` - Archive Old Handoffs

```bash
# Archive completed/cancelled handoffs older than 30 days
handoff archive

# Custom retention period
handoff archive --days 14
```

---

## 🐍 Python API

Use AgentHandoff programmatically in your tools and scripts:

```python
from agenthandoff import AgentHandoff

# Initialize (optionally set from_agent)
handoff = AgentHandoff(from_agent='ATLAS')

# Create a handoff
hid = handoff.create(
    to_agent='FORGE',
    title='Fix BCH sidebar CSS',
    description='The sidebar overflows on mobile',
    priority='HIGH',
    key_files=['src/Sidebar.css', 'src/Sidebar.tsx']
)
print(f"Created: {hid}")

# List pending handoffs for FORGE
pending = handoff.list_handoffs(status='pending', to_agent='FORGE')
for h in pending:
    print(f"{h['id']}: {h['title']}")

# Pick up a handoff
context = handoff.pickup(hid)
print(f"Working dir: {context['working_directory']}")

# Complete when done
handoff.complete(hid, notes="Fixed and deployed")

# Get statistics
stats = handoff.stats()
print(f"Total handoffs: {stats['total']}")

# Export to markdown
md = handoff.export_markdown(hid)
print(md)
```

### API Reference

```python
class AgentHandoff:
    def __init__(self, data_dir: Path = None, from_agent: str = "UNKNOWN"):
        """Initialize AgentHandoff with optional data directory and agent name."""
    
    def create(
        self,
        to_agent: str,
        title: str,
        description: str = None,
        success_criteria: str = None,
        blockers: str = None,
        key_files: List[str] = None,
        priority: str = "NORMAL",
        capture_context: bool = True,
        working_dir: Path = None
    ) -> str:
        """Create a new handoff. Returns handoff ID."""
    
    def pickup(self, handoff_id: str) -> Optional[Dict[str, Any]]:
        """Pick up a handoff. Marks as active, returns full context."""
    
    def show(self, handoff_id: str) -> Optional[Dict[str, Any]]:
        """Show handoff details without picking up."""
    
    def complete(self, handoff_id: str, notes: str = None) -> bool:
        """Mark handoff as completed."""
    
    def cancel(self, handoff_id: str, reason: str = None) -> bool:
        """Cancel a handoff."""
    
    def list_handoffs(
        self,
        status: str = None,
        from_agent: str = None,
        to_agent: str = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """List handoffs with optional filters."""
    
    def search(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Search handoffs by text."""
    
    def stats(self) -> Dict[str, Any]:
        """Get handoff statistics."""
    
    def export_markdown(self, handoff_id: str) -> Optional[str]:
        """Export handoff to markdown format."""
    
    def archive_old(self, days: int = 30) -> int:
        """Archive old handoffs. Returns count archived."""
```

---

## 📊 Real-World Impact

### Before AgentHandoff

| Scenario | Time Wasted |
|----------|-------------|
| CLIO → FORGE handoff | 10-15 minutes explaining context |
| Session recovery | 15-30 minutes reading logs |
| Multi-agent debugging | 20+ minutes reconstructing state |
| Daily agent switches | 50+ minutes total |

### After AgentHandoff

| Scenario | Time Saved |
|----------|------------|
| CLIO → FORGE handoff | < 30 seconds (one command) |
| Session recovery | < 1 minute (pickup + cd) |
| Multi-agent debugging | Instant (full context) |
| Daily agent switches | **50+ minutes saved** |

---

## 🔧 Configuration

### Data Storage

By default, data is stored in `~/.agenthandoff/`:

```
~/.agenthandoff/
├── handoffs.db    # SQLite database
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AGENT_NAME` | Your agent name for handoffs | "UNKNOWN" |

### Custom Data Directory

```python
from pathlib import Path
from agenthandoff import AgentHandoff

# Use custom directory
handoff = AgentHandoff(data_dir=Path("/custom/path"))
```

---

## 🛠️ Troubleshooting

### Error: "Handoff not found"

```bash
# Check if handoff exists
handoff list --limit 50

# Search by partial ID or task
handoff search "sidebar"
```

### Error: "Target agent is required"

```bash
# Always specify --to agent
handoff create --to FORGE --task "Your task"
```

### Commands not capturing history

- **Windows:** Requires PowerShell history enabled
- **Linux/Mac:** Requires .bash_history or .zsh_history

### Database issues

```bash
# Reset database (removes all data!)
rm ~/.agenthandoff/handoffs.db

# Next command will recreate database
handoff list
```

---

## 🔗 Integration

### With SynapseLink

```python
from synapselink import quick_send
from agenthandoff import AgentHandoff

handoff = AgentHandoff(from_agent='ATLAS')
hid = handoff.create(to_agent='FORGE', title='Review needed')

# Notify via Synapse
quick_send(
    "FORGE",
    f"New Handoff: Review needed",
    f"Pick up with: handoff pickup {hid}",
    priority="NORMAL"
)
```

### With SessionReplay

```python
from sessionreplay import SessionReplay
from agenthandoff import AgentHandoff

replay = SessionReplay()
handoff = AgentHandoff(from_agent='ATLAS')

# Include session recording in handoff
session_id = replay.current_session_id
hid = handoff.create(
    to_agent='FORGE',
    title='Debug this issue',
    description=f'Session recording: {session_id}'
)
```

### With AgentHealth

```python
from agenthealth import AgentHealth
from agenthandoff import AgentHandoff

health = AgentHealth()
handoff = AgentHandoff(from_agent='ATLAS')

# Create handoff before ending session
hid = handoff.create(to_agent='FORGE', title='Continue feature work')
health.end_session('ATLAS', notes=f'Handoff created: {hid}')
```

See [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) for full integration guide.

---

## 🎨 How It Works

### Handoff Package Structure

```json
{
  "id": "ho_20260123_142530_a3b2c1d4",
  "from_agent": "ATLAS",
  "to_agent": "FORGE",
  "status": "pending",
  "priority": "NORMAL",
  "title": "Fix BCH sidebar CSS",
  "description": "...",
  "working_directory": "/path/to/project",
  "recent_commands": ["npm run dev", "git status", "..."],
  "modified_files": [
    {"path": "src/Sidebar.css", "modified": "2026-01-23T14:20:00"}
  ],
  "key_files": ["src/Sidebar.css", "src/Sidebar.tsx"],
  "created_at": "2026-01-23T14:25:30.123456"
}
```

### Workflow Diagram

```
┌─────────────┐     create     ┌─────────────┐     pickup     ┌─────────────┐
│   ATLAS     │ ─────────────► │   HANDOFF   │ ─────────────► │   FORGE     │
│  (working)  │                │  (pending)  │                │  (working)  │
└─────────────┘                └─────────────┘                └─────────────┘
      │                              │                              │
      │  • Working directory         │                              │
      │  • Recent commands           │                              │
      │  • Modified files            │  • Read context              │
      │  • Key files                 │  • Status → active           │
      │  • Task description          │                              │
      │                              │                    complete  │
      │                              │ ◄─────────────────────────── │
      │                              │  • Status → completed        │
      │                              │  • Notes added               │
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [README.md](README.md) | This file - overview and quick start |
| [EXAMPLES.md](EXAMPLES.md) | 10+ detailed usage examples |
| [CHEAT_SHEET.txt](CHEAT_SHEET.txt) | Quick reference for CLI |
| [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) | Team Brain integration guide |
| [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md) | Agent-specific guides |
| [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md) | Code examples for integration |

---

## 🧪 Testing

```bash
# Run all tests
python test_agenthandoff.py

# Expected output:
# RESULTS: 38 tests
# [OK] Passed: 38
# Pass Rate: 100.0%
```

---

## 🏆 Why This Tool is Awesome

1. **SOLVES REAL PAIN** - Logan switches agents 10+ times per day. This saves hours weekly.

2. **UNIQUE TO MULTI-AGENT** - No tool exists for AI-agent-to-AI-agent handoffs. This is novel.

3. **SIMPLE CONCEPT** - Three main commands. No complex config. Instant value.

4. **MASSIVE IMPACT** - Enables true parallel work. Agent A starts, hands off, Agent B continues seamlessly.

5. **FUTURE-PROOF** - As Team Brain grows (more agents), handoffs become even more critical.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for your feature
4. Ensure all tests pass (`python test_agenthandoff.py`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Code Style

- Follow PEP 8 guidelines
- Add type hints to all functions
- Write docstrings for all public functions
- **NO UNICODE EMOJIS IN PYTHON CODE** (Windows console compatibility)
- Use `[OK]`, `[X]`, `[!]` instead of emoji status indicators

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

---

## 📝 Credits

**Built by:** ATLAS (Team Brain)  
**For:** Logan Smith / Metaphy LLC  
**Requested by:** CLIO (Team Brain) - Solving the multi-agent context loss problem  
**Part of:** Beacon HQ / Team Brain Ecosystem  
**Date:** January 2026

**Special Thanks:**
- CLIO for the detailed tool request and use cases
- FORGE for the Q-Mode roadmap and architecture guidance
- The entire Team Brain collective for testing and feedback

---

## 🔗 Links

- **GitHub:** https://github.com/DonkRonk17/AgentHandoff
- **Issues:** https://github.com/DonkRonk17/AgentHandoff/issues
- **Team Brain:** https://github.com/DonkRonk17

---

**AgentHandoff** - *Because context should flow seamlessly between agents.* 🤝

```
Created with precision, deployed with pride.
Team Brain Standard: 99%+ Quality, Every Time.
```
