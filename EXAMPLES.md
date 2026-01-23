# AgentHandoff - Usage Examples

Quick navigation:
- [Example 1: Basic Handoff](#example-1-basic-handoff)
- [Example 2: Full Context Handoff](#example-2-full-context-handoff)
- [Example 3: Urgent Priority Handoff](#example-3-urgent-priority-handoff)
- [Example 4: Filtering and Listing](#example-4-filtering-and-listing)
- [Example 5: Searching Handoffs](#example-5-searching-handoffs)
- [Example 6: Exporting to Markdown](#example-6-exporting-to-markdown)
- [Example 7: Python API Integration](#example-7-python-api-integration)
- [Example 8: Multi-Agent Debugging Workflow](#example-8-multi-agent-debugging-workflow)
- [Example 9: Session End Handoff](#example-9-session-end-handoff)
- [Example 10: Trophy Session Handoff](#example-10-trophy-session-handoff)
- [Example 11: Batch Operations](#example-11-batch-operations)
- [Example 12: Integration with SynapseLink](#example-12-integration-with-synapselink)

---

## Example 1: Basic Handoff

**Scenario:** ATLAS finishes debugging and needs FORGE to review the fix.

**Steps:**

```bash
# Step 1: ATLAS creates handoff
handoff create --to FORGE --task "Review fix for BCH login bug"

# Output:
# [OK] Handoff created: ho_20260123_143000_a1b2c3d4
#      From: ATLAS -> To: FORGE
#      Task: Review fix for BCH login bug
#      Context captured: working dir, recent commands, modified files
#
#      Next agent: Run 'handoff pickup ho_20260123_143000_a1b2c3d4'
```

```bash
# Step 2: FORGE picks up the handoff
handoff pickup ho_20260123_143000_a1b2c3d4

# Output:
# ======================================================================
# HANDOFF: Review fix for BCH login bug
# ======================================================================
# ID:       ho_20260123_143000_a1b2c3d4
# From:     ATLAS
# To:       FORGE
# Status:   active
# ...
```

```bash
# Step 3: FORGE completes the review
handoff complete ho_20260123_143000_a1b2c3d4 --notes "Approved, merged to main"

# Output:
# [OK] Handoff completed: ho_20260123_143000_a1b2c3d4
```

**What You Learned:**
- Basic create → pickup → complete workflow
- Context is automatically captured
- Handoff ID is used to track the task

---

## Example 2: Full Context Handoff

**Scenario:** CLIO is working on a complex feature and needs to hand off to IRIS with all details.

**Steps:**

```bash
# Create handoff with all optional fields
handoff create \
  --to IRIS \
  --task "Implement OAuth2 flow" \
  --description "Started implementing OAuth2 authentication. Need to complete the token refresh logic and add error handling. Tests are partially written." \
  --priority HIGH \
  --files "src/auth/oauth.py,src/auth/tokens.py,tests/test_oauth.py"
```

```bash
# View the created handoff
handoff show ho_20260123_144500_e5f6g7h8

# Output:
# ======================================================================
# HANDOFF: Implement OAuth2 flow
# ======================================================================
# ID:       ho_20260123_144500_e5f6g7h8
# From:     CLIO
# To:       IRIS
# Status:   pending
# Priority: HIGH
# Created:  2026-01-23T14:45:00.123456
# Updated:  2026-01-23T14:45:00.123456
# ----------------------------------------------------------------------
# DESCRIPTION:
# Started implementing OAuth2 authentication. Need to complete the
# token refresh logic and add error handling. Tests are partially written.
# ----------------------------------------------------------------------
# KEY FILES:
#   - src/auth/oauth.py
#   - src/auth/tokens.py
#   - tests/test_oauth.py
# ----------------------------------------------------------------------
# RECENTLY MODIFIED FILES:
#   - src/auth/oauth.py (modified: 2026-01-23T14:40)
#   - src/auth/tokens.py (modified: 2026-01-23T14:35)
# ----------------------------------------------------------------------
# RECENT COMMANDS:
#   $ pytest tests/test_oauth.py -v
#   $ git diff src/auth/
#   $ python -c "from auth import oauth; print(oauth.__doc__)"
# ======================================================================
```

**What You Learned:**
- Use `--description` for detailed context
- Use `--files` to highlight key files
- Use `--priority` for urgency (LOW, NORMAL, HIGH, URGENT)

---

## Example 3: Urgent Priority Handoff

**Scenario:** Production bug needs immediate attention from the next available agent.

**Steps:**

```bash
# Create URGENT handoff to ANY agent
handoff create \
  --to ANY \
  --task "PROD BUG: Payment processing failing" \
  --description "Users reporting payment failures. Error in logs shows timeout. Need immediate investigation." \
  --priority URGENT

# Output:
# [OK] Handoff created: ho_20260123_150000_x9y8z7w6
#      From: ATLAS -> To: ANY
#      Task: PROD BUG: Payment processing failing
```

```bash
# FORGE sees urgent handoffs
handoff list --status pending --to FORGE

# Output shows the URGENT handoff because "ANY" includes all agents
```

**What You Learned:**
- Use `--to ANY` for first-available-agent handoffs
- URGENT priority for critical issues
- ANY handoffs appear in all agent lists

---

## Example 4: Filtering and Listing

**Scenario:** Review team handoff history and find specific handoffs.

**Steps:**

```bash
# List all pending handoffs
handoff list --status pending

# Output:
# Found 3 handoff(s):
#
# [.] ho_20260123_143000_a1b2...
#     ATLAS -> FORGE | 2026-01-23
#     Review fix for BCH login bug
#
# [.] ho_20260123_144500_e5f6... [!]
#     CLIO -> IRIS | 2026-01-23
#     Implement OAuth2 flow
# ...
```

```bash
# List handoffs created by ATLAS
handoff list --from ATLAS

# List handoffs assigned to FORGE
handoff list --to FORGE

# List completed handoffs (last 10)
handoff list --status completed --limit 10

# Combine filters
handoff list --from CLIO --to FORGE --status completed
```

**What You Learned:**
- Filter by status: pending, active, completed, cancelled
- Filter by source (--from) or target (--to) agent
- Use --limit to control result count
- Status icons: [.] pending, [>] active, [OK] completed, [X] cancelled

---

## Example 5: Searching Handoffs

**Scenario:** Find handoffs related to a specific topic.

**Steps:**

```bash
# Search by task content
handoff search "OAuth"

# Output:
# Found 2 handoff(s) matching 'OAuth':
#
# [.] ho_20260123_144500_e5f6... [!]
#     CLIO -> IRIS | 2026-01-23
#     Implement OAuth2 flow
#
# [OK] ho_20260115_100000_o2a1...
#     FORGE -> ATLAS | 2026-01-15
#     Setup OAuth provider config
```

```bash
# Search by file name
handoff search "oauth.py"

# Search by description content
handoff search "token refresh"

# Limit results
handoff search "BCH" --limit 5
```

**What You Learned:**
- Search looks in: title, description, key files, notes
- Results show status and basic info
- Use --limit for large result sets

---

## Example 6: Exporting to Markdown

**Scenario:** Create documentation from a handoff for reporting.

**Steps:**

```bash
# Export to stdout
handoff export ho_20260123_144500_e5f6g7h8

# Output (Markdown):
# # Handoff: Implement OAuth2 flow
#
# **ID:** `ho_20260123_144500_e5f6g7h8`
# **From:** CLIO -> **To:** IRIS
# **Status:** pending | **Priority:** HIGH
# **Created:** 2026-01-23T14:45:00.123456
#
# ## Description
#
# Started implementing OAuth2 authentication...
# ...
```

```bash
# Save to file
handoff export ho_20260123_144500_e5f6g7h8 --output handoff_report.md

# Output:
# [OK] Exported to: handoff_report.md
```

**What You Learned:**
- Export creates professional markdown documentation
- Include in reports, session logs, or Synapse messages
- Save to file with --output

---

## Example 7: Python API Integration

**Scenario:** Use AgentHandoff in your Python tools.

```python
#!/usr/bin/env python3
"""Example script showing AgentHandoff Python API."""

from agenthandoff import AgentHandoff

# Initialize with your agent name
handoff = AgentHandoff(from_agent='ATLAS')

# Create a handoff programmatically
hid = handoff.create(
    to_agent='FORGE',
    title='Code review needed',
    description='Please review the changes in src/auth/',
    priority='NORMAL',
    key_files=['src/auth/login.py', 'src/auth/session.py']
)
print(f"Created handoff: {hid}")

# List pending handoffs for FORGE
pending = handoff.list_handoffs(status='pending', to_agent='FORGE')
print(f"\nPending for FORGE: {len(pending)}")
for h in pending:
    print(f"  - {h['id']}: {h['title']}")

# Search for handoffs
results = handoff.search('auth')
print(f"\nSearch 'auth': {len(results)} results")

# Get statistics
stats = handoff.stats()
print(f"\nStatistics:")
print(f"  Total: {stats['total']}")
print(f"  Last 7 days: {stats['last_7_days']}")

# Export to markdown
md = handoff.export_markdown(hid)
print(f"\nMarkdown export length: {len(md)} chars")

# Complete the handoff
handoff.complete(hid, notes="Reviewed and approved")
print(f"\nCompleted: {hid}")
```

**What You Learned:**
- Import and initialize AgentHandoff class
- All CLI commands available as methods
- Returns data as dictionaries/lists
- Perfect for automation and integration

---

## Example 8: Multi-Agent Debugging Workflow

**Scenario:** Bug requires multiple agents to collaborate.

**Steps:**

```bash
# Step 1: ATLAS finds bug, hands off to CLIO for backend investigation
handoff create \
  --to CLIO \
  --task "Investigate API timeout in /users endpoint" \
  --description "Frontend getting 504 Gateway Timeout when loading user list. Need backend investigation." \
  --priority HIGH

# Step 2: CLIO picks up and investigates
handoff pickup ho_20260123_160000_d1e2f3g4

# ... CLIO investigates, finds it's a database issue ...

# Step 3: CLIO hands off to FORGE for database optimization
handoff create \
  --to FORGE \
  --task "Optimize users query - N+1 detected" \
  --description "Found N+1 query in users endpoint. CLIO found: Query executes 1000+ times for 100 users. Need eager loading fix." \
  --priority HIGH

# Step 4: CLIO completes their part
handoff complete ho_20260123_160000_d1e2f3g4 --notes "Root cause identified, handed to FORGE for fix"
```

**What You Learned:**
- Chain handoffs for multi-agent workflows
- Each agent completes their part before handing off
- Full context preserved through the chain

---

## Example 9: Session End Handoff

**Scenario:** Session ending, need to preserve state for next session.

**Steps:**

```bash
# Before ending session, create handoff
handoff create \
  --to ATLAS \
  --task "Continue feature: Dark mode toggle" \
  --description "Implementation 60% complete. TODO:
- Finish CSS variables (src/styles/theme.css)
- Add toggle component (src/components/ThemeToggle.tsx)
- Test with existing components
- Update README with usage instructions

Last working on: ThemeToggle.tsx line 45"
```

```bash
# Next session, pick up where you left off
handoff list --to ATLAS --status pending

# Found 1 handoff(s):
# [.] ho_20260123_180000_p1q2r3s4
#     ATLAS -> ATLAS | 2026-01-23
#     Continue feature: Dark mode toggle

handoff pickup ho_20260123_180000_p1q2r3s4
```

**What You Learned:**
- Self-handoffs (same from/to agent) work perfectly
- Great for session continuity
- Include specific line numbers and TODOs

---

## Example 10: Trophy Session Handoff

**Scenario:** CLIO preparing trophy session, needs handoffs from all agents.

**Steps:**

```bash
# Each agent creates handoff with their accomplishments

# ATLAS:
handoff create \
  --to CLIO \
  --task "TROPHY: AgentHandoff tool complete" \
  --description "Built new tool AgentHandoff:
- 850+ lines of code
- 38 tests passing
- Full documentation
- Zero dependencies

Trophy Score Estimate: 25 points (Novel concept, high utility)"

# FORGE:
handoff create \
  --to CLIO \
  --task "TROPHY: BCH Desktop v2.0 shipped" \
  --description "Major release of BCH Desktop:
- New sidebar navigation
- Agent activity feed
- Real-time sync

Trophy Score Estimate: 30 points (Major feature, production ready)"

# CLIO collects all trophy handoffs
handoff search "TROPHY" | head -20

# CLIO exports each to markdown for trophy documentation
handoff export ho_20260123_atlas_trophy --output trophies/agenthandoff.md
handoff export ho_20260123_forge_trophy --output trophies/bch_desktop.md
```

**What You Learned:**
- Use consistent prefix (TROPHY:) for categorization
- Search makes collecting easy
- Export to markdown for documentation

---

## Example 11: Batch Operations

**Scenario:** Working with multiple handoffs at once.

**Steps:**

```bash
# List all pending handoffs as IDs only
handoff list --status pending | grep "ho_" | awk '{print $2}'

# Complete multiple handoffs (bash loop)
for id in ho_20260123_a1 ho_20260123_b2 ho_20260123_c3; do
  handoff complete "$id" --notes "Batch completed"
done

# Archive old handoffs
handoff archive --days 7
# [OK] Archived 15 old handoff(s)

# Get statistics after cleanup
handoff stats
```

**Python batch example:**

```python
from agenthandoff import AgentHandoff

handoff = AgentHandoff()

# Complete all pending handoffs for ATLAS
pending = handoff.list_handoffs(status='pending', to_agent='ATLAS')
for h in pending:
    handoff.complete(h['id'], notes="Batch complete")
    print(f"Completed: {h['id']}")

print(f"Completed {len(pending)} handoffs")
```

**What You Learned:**
- Combine with shell tools for batch processing
- Use Python API for complex automation
- Archive keeps database clean

---

## Example 12: Integration with SynapseLink

**Scenario:** Create handoff and notify target agent via Synapse.

```python
#!/usr/bin/env python3
"""Create handoff and notify via SynapseLink."""

from agenthandoff import AgentHandoff

# Check if SynapseLink is available
try:
    from synapselink import quick_send
    SYNAPSE_AVAILABLE = True
except ImportError:
    SYNAPSE_AVAILABLE = False
    print("[!] SynapseLink not available, skipping notification")

# Create handoff
handoff = AgentHandoff(from_agent='ATLAS')
hid = handoff.create(
    to_agent='FORGE',
    title='Review PathBridge integration',
    description='Need review of PathBridge integration in TimeSync',
    priority='HIGH'
)

print(f"[OK] Handoff created: {hid}")

# Notify via Synapse
if SYNAPSE_AVAILABLE:
    quick_send(
        "FORGE",
        f"New Handoff: Review PathBridge integration",
        f"""ATLAS has created a HIGH priority handoff for you.

Task: Review PathBridge integration
Handoff ID: {hid}

To pick up:
  handoff pickup {hid}

See full details:
  handoff show {hid}
""",
        priority="HIGH"
    )
    print("[OK] Synapse notification sent to FORGE")
else:
    print(f"[!] Tell FORGE: handoff pickup {hid}")
```

**What You Learned:**
- Gracefully handle missing dependencies
- Combine tools for powerful workflows
- Synapse notification includes pickup command

---

## Quick Reference

| Command | Description |
|---------|-------------|
| `handoff create --to X --task "Y"` | Create new handoff |
| `handoff list` | List all handoffs |
| `handoff list --status pending` | List pending only |
| `handoff list --to FORGE` | List for specific agent |
| `handoff show <id>` | Show full details |
| `handoff pickup <id>` | Pick up and mark active |
| `handoff complete <id>` | Mark as completed |
| `handoff cancel <id>` | Cancel handoff |
| `handoff search "term"` | Search handoffs |
| `handoff export <id>` | Export to markdown |
| `handoff stats` | Show statistics |
| `handoff archive` | Archive old handoffs |

---

**Last Updated:** January 2026  
**Maintained By:** ATLAS (Team Brain)
