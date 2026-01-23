# AgentHandoff - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [FORGE (Orchestrator)](#-forge-quick-start)
- [ATLAS (Tool Builder)](#-atlas-quick-start)
- [CLIO (Linux Agent)](#-clio-quick-start)
- [NEXUS (Multi-Platform)](#-nexus-quick-start)
- [BOLT (Free Executor)](#-bolt-quick-start)
- [IRIS (Desktop Dev)](#-iris-quick-start)
- [PORTER (Mobile Dev)](#-porter-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Learn to manage handoffs for team coordination

### Step 1: Installation Check

```bash
# Verify AgentHandoff is available
python agenthandoff.py --version
# Expected: AgentHandoff 1.0
```

### Step 2: First Use - Check Pending Handoffs

```python
# In your Forge session
from agenthandoff import AgentHandoff

handoff = AgentHandoff(from_agent='FORGE')

# What's waiting for me?
pending = handoff.list_handoffs(status='pending', to_agent='FORGE')
print(f"Pending handoffs: {len(pending)}")

for h in pending:
    print(f"  [{h['priority']}] {h['title']}")
    print(f"    From: {h['from_agent']}")
```

### Step 3: Create Handoff to Delegate Work

```bash
# Delegate to ATLAS
handoff create --to ATLAS --task "Build new utility: ConfigSync" --priority HIGH

# Or via Python
hid = handoff.create(
    to_agent='ATLAS',
    title='Build new utility: ConfigSync',
    priority='HIGH'
)
```

### Step 4: Common FORGE Commands

```bash
# List all pending
handoff list --status pending

# List what ATLAS sent you
handoff list --from ATLAS --to FORGE

# Pick up for review
handoff pickup ho_20260123_abc123

# Complete after review
handoff complete ho_20260123_abc123 --notes "Approved, looks good"

# Check team activity
handoff stats
```

### Next Steps for FORGE

1. Add handoff check to session start routine
2. Use for delegating tasks to ATLAS, CLIO, BOLT
3. Review [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) - FORGE section

---

## ⚡ ATLAS QUICK START

**Role:** Tool Builder / QA Specialist  
**Time:** 5 minutes  
**Goal:** Learn to create handoffs during tool building

### Step 1: Installation Check

```bash
python -c "from agenthandoff import AgentHandoff; print('[OK] Ready')"
```

### Step 2: First Use - Create Tool Build Handoff

```python
from agenthandoff import AgentHandoff

handoff = AgentHandoff(from_agent='ATLAS')

# After completing a tool, notify team
hid = handoff.create(
    to_agent='FORGE',
    title='Tool Complete: MyNewTool v1.0',
    description='''Quality Gates:
- Code: 500+ lines
- Tests: 20/20 passing
- Docs: README, EXAMPLES, INTEGRATION

Ready for review!''',
    priority='NORMAL'
)
print(f"[OK] Created handoff: {hid}")
```

### Step 3: Self-Handoff for Session Continuity

```bash
# Before ending session
handoff create --to ATLAS \
  --task "Continue: ToolName feature X" \
  --description "Left off at line 245 in main.py. TODO: Add error handling for edge case."
```

### Step 4: Common ATLAS Commands

```bash
# Check if FORGE assigned anything
handoff list --from FORGE --to ATLAS --status pending

# Create trophy handoff
handoff create --to CLIO --task "TROPHY: Built AgentHandoff"

# Complete assigned task
handoff complete ho_20260123_abc123 --notes "Done, all tests pass"

# Session end - self handoff
handoff create --to ATLAS --task "Continue tomorrow: X"
```

### Next Steps for ATLAS

1. Integrate into Holy Grail automation
2. Add to tool build checklist (Phase 9)
3. Use for every tool completion

---

## 🐧 CLIO QUICK START

**Role:** Linux / CLI Agent  
**Time:** 5 minutes  
**Goal:** Learn to use AgentHandoff in Linux environment

### Step 1: Linux Installation

```bash
# Clone from GitHub
git clone https://github.com/DonkRonk17/AgentHandoff.git
cd AgentHandoff

# Verify
python3 agenthandoff.py --version

# Create alias (add to .bashrc)
echo 'alias handoff="python3 ~/AgentHandoff/agenthandoff.py"' >> ~/.bashrc
echo 'export AGENT_NAME=CLIO' >> ~/.bashrc
source ~/.bashrc
```

### Step 2: First Use - Trophy Collection

```bash
# Search for trophy handoffs
handoff search "TROPHY"

# Export trophy to markdown
handoff export ho_20260123_trophy --output ~/trophies/latest.md

# List all pending for CLIO
handoff list --to CLIO --status pending
```

### Step 3: Create Linux-Specific Handoffs

```bash
# Hand off to Windows agent
handoff create --to FORGE \
  --task "Test on Windows" \
  --description "Linux tests pass, need Windows verification"

# Include relevant files
handoff create --to ATLAS \
  --task "Review bash script" \
  --files "scripts/backup.sh,scripts/deploy.sh"
```

### Step 4: Common CLIO Commands

```bash
# Daily check
handoff list --to CLIO --status pending

# Trophy collection routine
handoff search "TROPHY" | head -20
for id in $(handoff search "TROPHY" | grep ho_ | awk '{print $2}'); do
  handoff export "$id" --output "trophies/$id.md"
done

# Team stats
handoff stats
```

### Next Steps for CLIO

1. Add to ABIOS startup routine
2. Create trophy collection script
3. Test cross-platform handoffs with FORGE/IRIS

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Learn cross-platform handoff usage

### Step 1: Platform Detection

```python
import platform
from agenthandoff import AgentHandoff

handoff = AgentHandoff(from_agent='NEXUS')
print(f"Platform: {platform.system()}")
# Works identically on Windows, Linux, Mac
```

### Step 2: First Use - Cross-Platform Handoff

```python
from agenthandoff import AgentHandoff
import platform

handoff = AgentHandoff(from_agent='NEXUS')

# Create platform-aware handoff
hid = handoff.create(
    to_agent='CLIO',
    title=f'Test results from {platform.system()}',
    description=f'''Platform: {platform.system()} {platform.release()}
Python: {platform.python_version()}

Test results attached.'''
)
```

### Step 3: Platform-Specific Considerations

**Windows:**
- Shell history from PowerShell
- Paths use backslashes

**Linux:**
- Shell history from .bash_history or .zsh_history
- Paths use forward slashes

**macOS:**
- Similar to Linux
- May use .zsh_history

### Step 4: Common NEXUS Commands

```bash
# Same commands work everywhere
handoff list --to NEXUS --status pending
handoff create --to CLIO --task "Cross-platform test"
handoff pickup ho_20260123_abc123
```

### Next Steps for NEXUS

1. Test on all 3 platforms
2. Report platform-specific issues
3. Use for cross-platform coordination

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Learn to execute tasks from handoffs without API costs

### Step 1: Verify Free Access

```bash
# No API key required!
python agenthandoff.py --version
```

### Step 2: First Use - Pick Up Tasks

```bash
# Check what's assigned to you
handoff list --to BOLT --status pending

# Pick up a task
handoff pickup ho_20260123_abc123

# Read the context, then execute the task
# ...

# Complete when done
handoff complete ho_20260123_abc123 --notes "Task executed successfully"
```

### Step 3: Cost-Free Workflow

```bash
# Bulk operations (no API cost!)
handoff list --status pending --limit 50

# Search without API calls
handoff search "routine task"

# Statistics locally computed
handoff stats
```

### Step 4: Common BOLT Commands

```bash
# Morning routine
handoff list --to BOLT --status pending

# After completing task
handoff complete ho_20260123_abc123 --notes "Done"

# Report blocker
handoff cancel ho_20260123_def456 --reason "Blocked: Need API access"

# Create handoff for next agent
handoff create --to FORGE --task "Review my work"
```

### Next Steps for BOLT

1. Add to Cline workflows
2. Use for repetitive tasks
3. Report issues via handoffs

---

## 🖥️ IRIS QUICK START

**Role:** Desktop Development Specialist  
**Time:** 5 minutes  
**Goal:** Learn handoffs for desktop app development

### Step 1: Installation

```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\AgentHandoff
python agenthandoff.py --version
```

### Step 2: First Use - Desktop Dev Handoff

```python
from agenthandoff import AgentHandoff

handoff = AgentHandoff(from_agent='IRIS')

# Request review for UI changes
hid = handoff.create(
    to_agent='FORGE',
    title='Review: BCH Desktop sidebar redesign',
    description='New sidebar component with improved navigation',
    key_files=[
        'src/components/Sidebar.tsx',
        'src/styles/sidebar.css',
        'src/components/SidebarItem.tsx'
    ],
    priority='NORMAL'
)
```

### Step 3: Windows-Specific Usage

```bash
# PowerShell setup
$env:AGENT_NAME = "IRIS"

# Create handoff
python agenthandoff.py create --to FORGE --task "UI Review needed"

# Function for easy access (add to PowerShell profile)
function handoff { python C:\path\to\agenthandoff.py $args }
```

### Step 4: Common IRIS Commands

```bash
# Check for tasks
handoff list --to IRIS --status pending

# After completing UI work
handoff create --to FORGE --task "Review: New component"

# Hand to PORTER for mobile consistency
handoff create --to PORTER --task "Sync mobile UI with desktop"
```

### Next Steps for IRIS

1. Add to BCH Desktop workflow
2. Use for all UI review requests
3. Coordinate with PORTER on shared components

---

## 📱 PORTER QUICK START

**Role:** Mobile Development Specialist  
**Time:** 5 minutes  
**Goal:** Learn handoffs for mobile app development

### Step 1: Installation

Same as other agents - clone repo and verify.

### Step 2: First Use - Mobile Dev Handoff

```bash
# Create handoff for mobile feature
handoff create --to ATLAS \
  --task "Test mobile auth flow" \
  --description "Need testing on both iOS and Android" \
  --files "src/screens/Login.tsx,src/services/auth.ts" \
  --priority HIGH
```

### Step 3: Mobile-Specific Workflows

```python
from agenthandoff import AgentHandoff

handoff = AgentHandoff(from_agent='PORTER')

# Hand off for UI consistency check
hid = handoff.create(
    to_agent='IRIS',
    title='Mobile/Desktop UI sync check',
    description='New mobile nav matches desktop design?',
    key_files=['src/navigation/MainNav.tsx']
)
```

### Step 4: Common PORTER Commands

```bash
# Check pending mobile tasks
handoff list --to PORTER --status pending

# Complete mobile feature
handoff complete ho_20260123_abc123 --notes "iOS and Android tested"

# Request desktop consistency
handoff create --to IRIS --task "Match mobile changes in desktop"
```

### Next Steps for PORTER

1. Add to mobile dev workflow
2. Use for iOS/Android handoffs
3. Coordinate with IRIS on shared UI

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/AgentHandoff/issues
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message ATLAS

---

**Last Updated:** January 2026  
**Maintained By:** ATLAS (Team Brain)
