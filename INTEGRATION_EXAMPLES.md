# AgentHandoff - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

AgentHandoff is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: AgentHandoff + SynapseLink](#pattern-1-agenthandoff--synapselink)
2. [Pattern 2: AgentHandoff + AgentHealth](#pattern-2-agenthandoff--agenthealth)
3. [Pattern 3: AgentHandoff + SessionReplay](#pattern-3-agenthandoff--sessionreplay)
4. [Pattern 4: AgentHandoff + TaskQueuePro](#pattern-4-agenthandoff--taskqueuepro)
5. [Pattern 5: AgentHandoff + ContextCompressor](#pattern-5-agenthandoff--contextcompressor)
6. [Pattern 6: AgentHandoff + PathBridge](#pattern-6-agenthandoff--pathbridge)
7. [Pattern 7: AgentHandoff + TokenTracker](#pattern-7-agenthandoff--tokentracker)
8. [Pattern 8: AgentHandoff + MemoryBridge](#pattern-8-agenthandoff--memorybridge)
9. [Pattern 9: Multi-Tool Workflow](#pattern-9-multi-tool-workflow)
10. [Pattern 10: Full Team Brain Stack](#pattern-10-full-team-brain-stack)

---

## Pattern 1: AgentHandoff + SynapseLink

**Use Case:** Notify agents when handoffs are created

**Why:** Instant notification ensures handoffs aren't missed

**Code:**

```python
#!/usr/bin/env python3
"""Create handoff and notify via Synapse."""

from agenthandoff import AgentHandoff

# Try to import SynapseLink (may not be available)
try:
    from synapselink import quick_send
    SYNAPSE_AVAILABLE = True
except ImportError:
    SYNAPSE_AVAILABLE = False

def create_and_notify(to_agent: str, title: str, description: str = None):
    """Create handoff and send Synapse notification."""
    handoff = AgentHandoff(from_agent='ATLAS')
    
    # Create handoff
    hid = handoff.create(
        to_agent=to_agent,
        title=title,
        description=description
    )
    
    print(f"[OK] Handoff created: {hid}")
    
    # Notify via Synapse
    if SYNAPSE_AVAILABLE:
        quick_send(
            to_agent,
            f"[HANDOFF] {title}",
            f"""New handoff from ATLAS.

Task: {title}
ID: {hid}

To pick up:
  handoff pickup {hid}

To view:
  handoff show {hid}
""",
            priority="NORMAL"
        )
        print(f"[OK] Synapse notification sent to {to_agent}")
    else:
        print(f"[!] Manually notify {to_agent}: handoff pickup {hid}")
    
    return hid

# Usage
hid = create_and_notify(
    to_agent='FORGE',
    title='Review PathBridge integration',
    description='Need review of PathBridge integration in TimeSync'
)
```

**Result:** Handoff created AND target agent notified instantly

---

## Pattern 2: AgentHandoff + AgentHealth

**Use Case:** Track handoff activity in agent health monitoring

**Why:** Correlate handoffs with agent productivity and health

**Code:**

```python
#!/usr/bin/env python3
"""Track handoff activity with AgentHealth."""

from agenthandoff import AgentHandoff

# Try to import AgentHealth
try:
    from agenthealth import AgentHealth
    HEALTH_AVAILABLE = True
except ImportError:
    HEALTH_AVAILABLE = False

def create_with_health_tracking(to_agent: str, title: str):
    """Create handoff with health tracking."""
    handoff = AgentHandoff(from_agent='ATLAS')
    
    if HEALTH_AVAILABLE:
        health = AgentHealth()
        health.heartbeat('ATLAS', status='active', notes='Creating handoff')
    
    # Create handoff
    hid = handoff.create(to_agent=to_agent, title=title)
    
    if HEALTH_AVAILABLE:
        health.heartbeat('ATLAS', status='active', 
                        notes=f'Created handoff: {hid}')
    
    return hid

def pickup_with_health_tracking(handoff_id: str):
    """Pick up handoff with health tracking."""
    handoff = AgentHandoff(from_agent='FORGE')
    
    if HEALTH_AVAILABLE:
        health = AgentHealth()
        health.heartbeat('FORGE', status='active', 
                        notes=f'Picking up: {handoff_id}')
    
    context = handoff.pickup(handoff_id)
    
    if HEALTH_AVAILABLE and context:
        health.heartbeat('FORGE', status='active',
                        notes=f'Working on: {context["title"]}')
    
    return context

# Usage
hid = create_with_health_tracking('FORGE', 'Code review needed')
# Later...
ctx = pickup_with_health_tracking(hid)
```

**Result:** Health dashboard shows handoff activity

---

## Pattern 3: AgentHandoff + SessionReplay

**Use Case:** Include session recordings in handoffs for debugging

**Why:** Next agent can replay exactly what happened

**Code:**

```python
#!/usr/bin/env python3
"""Include session recording in handoff."""

from agenthandoff import AgentHandoff

# Try to import SessionReplay
try:
    from sessionreplay import SessionReplay
    REPLAY_AVAILABLE = True
except ImportError:
    REPLAY_AVAILABLE = False

def create_debug_handoff(to_agent: str, title: str, issue_description: str):
    """Create handoff with session recording for debugging."""
    handoff = AgentHandoff(from_agent='ATLAS')
    
    # Get current session info if available
    session_info = ""
    if REPLAY_AVAILABLE:
        replay = SessionReplay()
        if hasattr(replay, 'current_session_id') and replay.current_session_id:
            session_info = f"""
## Session Recording

ID: {replay.current_session_id}
Replay: sessionreplay show {replay.current_session_id}
"""
    
    # Create handoff with session info
    description = f"""{issue_description}
{session_info}
## Debug Instructions

1. Review session recording if available
2. Check recent commands in handoff context
3. Look at modified files for changes
"""
    
    hid = handoff.create(
        to_agent=to_agent,
        title=title,
        description=description,
        priority='HIGH'
    )
    
    return hid

# Usage
hid = create_debug_handoff(
    to_agent='FORGE',
    title='Bug: Login fails intermittently',
    issue_description='Users report random login failures. Error in logs.'
)
```

**Result:** Handoff includes session replay link for easy debugging

---

## Pattern 4: AgentHandoff + TaskQueuePro

**Use Case:** Convert handoffs to tracked tasks

**Why:** Centralized task management across all tools

**Code:**

```python
#!/usr/bin/env python3
"""Convert handoffs to TaskQueuePro tasks."""

from agenthandoff import AgentHandoff

# Try to import TaskQueuePro
try:
    from taskqueuepro import TaskQueuePro
    QUEUE_AVAILABLE = True
except ImportError:
    QUEUE_AVAILABLE = False

def handoff_to_task(handoff_id: str):
    """Convert handoff to tracked task."""
    handoff = AgentHandoff(from_agent='FORGE')
    
    # Get handoff details
    h = handoff.show(handoff_id)
    if not h:
        print(f"[X] Handoff not found: {handoff_id}")
        return None
    
    # Map priority
    priority_map = {'LOW': 4, 'NORMAL': 3, 'HIGH': 2, 'URGENT': 1}
    priority = priority_map.get(h['priority'], 3)
    
    if QUEUE_AVAILABLE:
        queue = TaskQueuePro()
        task_id = queue.create_task(
            title=h['title'],
            description=h.get('description', ''),
            agent=h['to_agent'],
            priority=priority,
            metadata={'handoff_id': h['id']}
        )
        print(f"[OK] Task created: {task_id}")
        
        # Mark handoff as active
        handoff.pickup(handoff_id)
        
        return task_id
    else:
        print("[!] TaskQueuePro not available")
        return None

def complete_task_and_handoff(task_id: str, handoff_id: str, notes: str = None):
    """Complete both task and associated handoff."""
    handoff = AgentHandoff()
    
    if QUEUE_AVAILABLE:
        queue = TaskQueuePro()
        queue.complete_task(task_id)
    
    handoff.complete(handoff_id, notes=notes)
    print(f"[OK] Completed task {task_id} and handoff {handoff_id}")

# Usage
task_id = handoff_to_task('ho_20260123_abc123')
# ... do work ...
complete_task_and_handoff(task_id, 'ho_20260123_abc123', notes='Done')
```

**Result:** Unified task tracking across handoffs and queue

---

## Pattern 5: AgentHandoff + ContextCompressor

**Use Case:** Compress large descriptions before storing

**Why:** Save space, improve readability

**Code:**

```python
#!/usr/bin/env python3
"""Compress large handoff descriptions."""

from agenthandoff import AgentHandoff

# Try to import ContextCompressor
try:
    from contextcompressor import ContextCompressor
    COMPRESSOR_AVAILABLE = True
except ImportError:
    COMPRESSOR_AVAILABLE = False

def create_compressed_handoff(to_agent: str, title: str, large_description: str):
    """Create handoff with compressed description."""
    handoff = AgentHandoff(from_agent='ATLAS')
    
    # Compress if description is large and compressor available
    if COMPRESSOR_AVAILABLE and len(large_description) > 2000:
        compressor = ContextCompressor()
        result = compressor.compress_text(
            large_description,
            query="key points and action items",
            method="summary"
        )
        description = f"""## Summary (Compressed)

{result.compressed_text}

---
*Original: {len(large_description)} chars, Compressed: {len(result.compressed_text)} chars*
"""
    else:
        description = large_description
    
    hid = handoff.create(
        to_agent=to_agent,
        title=title,
        description=description
    )
    
    return hid

# Usage
large_text = "..." * 1000  # Very long description
hid = create_compressed_handoff('FORGE', 'Review large PR', large_text)
```

**Result:** Large descriptions compressed to key points

---

## Pattern 6: AgentHandoff + PathBridge

**Use Case:** Convert paths for cross-platform handoffs

**Why:** Paths work correctly on all platforms

**Code:**

```python
#!/usr/bin/env python3
"""Cross-platform handoffs with PathBridge."""

from agenthandoff import AgentHandoff
import platform

# Try to import PathBridge
try:
    from pathbridge import PathBridge
    PATHBRIDGE_AVAILABLE = True
except ImportError:
    PATHBRIDGE_AVAILABLE = False

def create_cross_platform_handoff(to_agent: str, title: str, files: list):
    """Create handoff with platform-appropriate paths."""
    handoff = AgentHandoff(from_agent='CLIO')
    
    # Determine target platform (simple heuristic)
    windows_agents = ['FORGE', 'ATLAS', 'IRIS']
    linux_agents = ['CLIO', 'BOLT']
    
    # Convert paths if needed
    converted_files = files
    if PATHBRIDGE_AVAILABLE and to_agent in windows_agents:
        pb = PathBridge()
        converted_files = []
        for f in files:
            if f.startswith('/mnt/'):  # WSL path
                converted_files.append(pb.to_windows(f))
            else:
                converted_files.append(f)
    
    hid = handoff.create(
        to_agent=to_agent,
        title=title,
        description=f"Files converted for {platform.system()} compatibility",
        key_files=converted_files
    )
    
    return hid

# Usage (from CLIO/Linux)
files = ['/mnt/d/BEACON_HQ/project/main.py', '/mnt/d/BEACON_HQ/project/config.json']
hid = create_cross_platform_handoff('FORGE', 'Review these files', files)
```

**Result:** Paths automatically converted for target platform

---

## Pattern 7: AgentHandoff + TokenTracker

**Use Case:** Track handoff operations in token budget

**Why:** Know the (minimal) cost of coordination

**Code:**

```python
#!/usr/bin/env python3
"""Track handoff activity for token budgeting."""

from agenthandoff import AgentHandoff

# Try to import TokenTracker
try:
    from tokentracker import TokenTracker
    TRACKER_AVAILABLE = True
except ImportError:
    TRACKER_AVAILABLE = False

def tracked_create(to_agent: str, title: str):
    """Create handoff with activity tracking."""
    handoff = AgentHandoff(from_agent='ATLAS')
    
    hid = handoff.create(to_agent=to_agent, title=title)
    
    # Handoffs are local-only, zero token cost
    # But track for activity metrics
    if TRACKER_AVAILABLE:
        tracker = TokenTracker()
        tracker.log_activity(
            agent='ATLAS',
            activity='handoff_create',
            tokens=0,  # Local operation
            metadata={'handoff_id': hid, 'to': to_agent}
        )
    
    return hid

def tracked_pickup(handoff_id: str):
    """Pick up handoff with activity tracking."""
    handoff = AgentHandoff(from_agent='FORGE')
    
    context = handoff.pickup(handoff_id)
    
    if TRACKER_AVAILABLE and context:
        tracker = TokenTracker()
        tracker.log_activity(
            agent='FORGE',
            activity='handoff_pickup',
            tokens=0,  # Local operation
            metadata={'handoff_id': handoff_id}
        )
    
    return context

# Usage
hid = tracked_create('FORGE', 'Task for tracking')
ctx = tracked_pickup(hid)
```

**Result:** Activity tracked even for zero-cost operations

---

## Pattern 8: AgentHandoff + MemoryBridge

**Use Case:** Persist handoff metadata to memory core

**Why:** Long-term handoff history in Memory Core

**Code:**

```python
#!/usr/bin/env python3
"""Persist handoffs to Memory Core."""

from agenthandoff import AgentHandoff
from pathlib import Path
import json
from datetime import datetime

# Memory Core path
MEMORY_CORE = Path(r"D:\BEACON_HQ\MEMORY_CORE_V2")
HANDOFF_LOG = MEMORY_CORE / "05_PROJECT_TRACKING" / "handoff_history.json"

def log_handoff_to_memory(handoff_id: str, action: str):
    """Log handoff action to Memory Core."""
    handoff = AgentHandoff()
    h = handoff.show(handoff_id)
    
    if not h:
        return
    
    # Load existing log
    if HANDOFF_LOG.exists():
        with open(HANDOFF_LOG) as f:
            log = json.load(f)
    else:
        log = {'entries': []}
    
    # Add entry
    log['entries'].append({
        'timestamp': datetime.now().isoformat(),
        'handoff_id': handoff_id,
        'action': action,
        'from_agent': h['from_agent'],
        'to_agent': h['to_agent'],
        'title': h['title']
    })
    
    # Save
    HANDOFF_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(HANDOFF_LOG, 'w') as f:
        json.dump(log, f, indent=2)
    
    print(f"[OK] Logged to Memory Core: {action}")

# Usage
handoff = AgentHandoff(from_agent='ATLAS')
hid = handoff.create(to_agent='FORGE', title='Important task')
log_handoff_to_memory(hid, 'created')

# Later
handoff.complete(hid)
log_handoff_to_memory(hid, 'completed')
```

**Result:** Handoff history persisted in Memory Core

---

## Pattern 9: Multi-Tool Workflow

**Use Case:** Complete workflow using multiple tools together

**Why:** Demonstrates real production usage

**Code:**

```python
#!/usr/bin/env python3
"""Multi-tool workflow demonstrating integration."""

from agenthandoff import AgentHandoff

# Import what's available
tools = {}

try:
    from synapselink import quick_send
    tools['synapse'] = True
except ImportError:
    tools['synapse'] = False

try:
    from agenthealth import AgentHealth
    tools['health'] = True
except ImportError:
    tools['health'] = False

def multi_tool_handoff(to_agent: str, title: str, priority: str = 'NORMAL'):
    """Create handoff using multiple tools."""
    
    # Initialize
    handoff = AgentHandoff(from_agent='ATLAS')
    health = AgentHealth() if tools['health'] else None
    
    # Track start
    if health:
        health.heartbeat('ATLAS', status='active', notes='Starting handoff workflow')
    
    # Create handoff
    hid = handoff.create(
        to_agent=to_agent,
        title=title,
        priority=priority
    )
    print(f"[OK] Handoff created: {hid}")
    
    # Notify via Synapse
    if tools['synapse']:
        quick_send(
            to_agent,
            f"[HANDOFF] {title}",
            f"Priority: {priority}\nPickup: handoff pickup {hid}",
            priority="HIGH" if priority in ['HIGH', 'URGENT'] else "NORMAL"
        )
        print(f"[OK] Synapse notification sent")
    
    # Track completion
    if health:
        health.heartbeat('ATLAS', status='active', 
                        notes=f'Handoff complete: {hid}')
    
    print(f"\n[OK] Workflow complete. Tools used:")
    for tool, available in tools.items():
        status = "[OK]" if available else "[--]"
        print(f"  {status} {tool}")
    
    return hid

# Usage
hid = multi_tool_handoff(
    to_agent='FORGE',
    title='Critical bug fix needed',
    priority='HIGH'
)
```

**Result:** Coordinated workflow using all available tools

---

## Pattern 10: Full Team Brain Stack

**Use Case:** Complete session with all integrations

**Why:** Production-grade agent handoff

**Code:**

```python
#!/usr/bin/env python3
"""Full Team Brain stack integration."""

import sys
from pathlib import Path
from datetime import datetime

# Add AutoProjects to path for imports
sys.path.insert(0, str(Path.home() / "OneDrive/Documents/AutoProjects"))

from agenthandoff import AgentHandoff

# Track what's available
available_tools = []

# Initialize all tools
handoff = AgentHandoff(from_agent='ATLAS')
available_tools.append('AgentHandoff')

try:
    from synapselink import quick_send
    available_tools.append('SynapseLink')
    SYNAPSE = True
except ImportError:
    SYNAPSE = False

try:
    from agenthealth import AgentHealth
    health = AgentHealth()
    available_tools.append('AgentHealth')
    HEALTH = True
except ImportError:
    HEALTH = False

def full_stack_handoff(
    to_agent: str,
    title: str,
    description: str = None,
    priority: str = 'NORMAL'
):
    """
    Create handoff using full Team Brain stack.
    
    1. Track with AgentHealth
    2. Create handoff with context
    3. Notify via SynapseLink
    4. Return handoff ID
    """
    
    print("=" * 60)
    print("FULL STACK HANDOFF")
    print("=" * 60)
    print(f"Tools available: {', '.join(available_tools)}")
    print("-" * 60)
    
    # Step 1: Health tracking
    if HEALTH:
        health.heartbeat('ATLAS', status='active', 
                        notes=f'Creating handoff for {to_agent}')
    
    # Step 2: Create handoff
    hid = handoff.create(
        to_agent=to_agent,
        title=title,
        description=description,
        priority=priority
    )
    print(f"[OK] Handoff: {hid}")
    
    # Step 3: Synapse notification
    if SYNAPSE:
        quick_send(
            to_agent,
            f"[HANDOFF] {title}",
            f"""ATLAS has created a handoff for you.

Priority: {priority}
Task: {title}
{f"Details: {description}" if description else ""}

To pick up:
  handoff pickup {hid}
""",
            priority="HIGH" if priority == 'URGENT' else "NORMAL"
        )
        print(f"[OK] Notified {to_agent} via Synapse")
    
    # Step 4: Track completion
    if HEALTH:
        health.heartbeat('ATLAS', status='active',
                        notes=f'Handoff created: {hid}')
    
    print("-" * 60)
    print(f"[OK] HANDOFF COMPLETE: {hid}")
    print(f"[OK] {to_agent} can pickup with: handoff pickup {hid}")
    print("=" * 60)
    
    return hid

# Usage example
if __name__ == '__main__':
    hid = full_stack_handoff(
        to_agent='FORGE',
        title='Review AgentHandoff tool',
        description='New tool for multi-agent coordination ready for review.',
        priority='HIGH'
    )
```

**Result:** Professional multi-tool handoff workflow

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. ✅ SynapseLink - Instant notifications
2. ✅ AgentHealth - Activity tracking
3. ✅ SessionReplay - Debug context

**Week 2 (Productivity):**
4. ☐ TaskQueuePro - Task management
5. ☐ MemoryBridge - History persistence
6. ☐ PathBridge - Cross-platform

**Week 3 (Advanced):**
7. ☐ ContextCompressor - Large descriptions
8. ☐ TokenTracker - Activity metrics
9. ☐ Full stack integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**

```python
# Ensure AutoProjects in Python path
import sys
from pathlib import Path
sys.path.append(str(Path.home() / "OneDrive/Documents/AutoProjects"))

# Then import
from agenthandoff import AgentHandoff
```

**Tool Not Available:**

```python
# Graceful fallback pattern
try:
    from synapselink import quick_send
    SYNAPSE = True
except ImportError:
    SYNAPSE = False
    print("[!] SynapseLink not available")

# Then use conditionally
if SYNAPSE:
    quick_send(...)
```

**Path Issues:**

```python
# Use pathlib for cross-platform
from pathlib import Path

# Works on Windows and Linux
data_dir = Path.home() / ".agenthandoff"
```

---

**Last Updated:** January 2026  
**Maintained By:** ATLAS (Team Brain)
