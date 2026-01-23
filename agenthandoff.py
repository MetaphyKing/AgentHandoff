#!/usr/bin/env python3
"""
AgentHandoff - Seamless Context Transfer Between AI Agents

Type 'handoff create' before switching agents. Type 'handoff pickup' when
new agent starts. Context magically transfers. No manual explanation needed.

This tool captures the current working state (directory, recent commands,
modified files, task description) and packages it for the next agent to
pick up seamlessly. Eliminates context loss during agent switches.

Author: ATLAS (Team Brain)
For: Logan Smith / Metaphy LLC
Version: 1.0
Date: January 2026
License: MIT
"""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# =============================================================================
# CONFIGURATION
# =============================================================================

DEFAULT_DATA_DIR = Path.home() / ".agenthandoff"
DATABASE_NAME = "handoffs.db"
MAX_COMMAND_HISTORY = 20
MAX_FILE_PREVIEW_LINES = 50
ARCHIVE_DAYS = 30

# Status constants
STATUS_PENDING = "pending"
STATUS_ACTIVE = "active"
STATUS_COMPLETED = "completed"
STATUS_CANCELLED = "cancelled"

# Priority constants
PRIORITY_LOW = "LOW"
PRIORITY_NORMAL = "NORMAL"
PRIORITY_HIGH = "HIGH"
PRIORITY_URGENT = "URGENT"

# Known Team Brain agents
KNOWN_AGENTS = [
    "FORGE", "ATLAS", "CLIO", "NEXUS", "BOLT", "IRIS", "PORTER",
    "GEMINI", "GROK", "CLAUDE", "LOGAN", "ANY"
]


# =============================================================================
# DATABASE MANAGEMENT
# =============================================================================

class Database:
    """SQLite database manager for handoff storage."""

    def __init__(self, data_dir: Path = None):
        """
        Initialize database connection.

        Args:
            data_dir: Directory for storing database. Defaults to ~/.agenthandoff/
        """
        self.data_dir = data_dir or DEFAULT_DATA_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / DATABASE_NAME
        self._init_database()

    def _init_database(self) -> None:
        """Create database tables if they don't exist."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS handoffs (
                    id TEXT PRIMARY KEY,
                    from_agent TEXT NOT NULL,
                    to_agent TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    priority TEXT NOT NULL DEFAULT 'NORMAL',
                    title TEXT NOT NULL,
                    description TEXT,
                    success_criteria TEXT,
                    blockers TEXT,
                    working_directory TEXT,
                    recent_commands TEXT,
                    modified_files TEXT,
                    key_files TEXT,
                    synapse_messages TEXT,
                    session_bookmarks TEXT,
                    github_urls TEXT,
                    notes TEXT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_status ON handoffs(status)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_to_agent ON handoffs(to_agent)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_from_agent ON handoffs(from_agent)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_created_at ON handoffs(created_at)
            """)
            conn.commit()

    def _dict_factory(self, cursor: sqlite3.Cursor, row: tuple) -> dict:
        """Convert SQLite row to dictionary."""
        return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}

    def create_handoff(self, handoff: Dict[str, Any]) -> str:
        """
        Create a new handoff record.

        Args:
            handoff: Dictionary containing handoff data

        Returns:
            The handoff ID
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO handoffs (
                    id, from_agent, to_agent, created_at, updated_at, status, priority,
                    title, description, success_criteria, blockers,
                    working_directory, recent_commands, modified_files, key_files,
                    synapse_messages, session_bookmarks, github_urls, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                handoff['id'],
                handoff['from_agent'],
                handoff['to_agent'],
                handoff['created_at'],
                handoff['updated_at'],
                handoff.get('status', STATUS_PENDING),
                handoff.get('priority', PRIORITY_NORMAL),
                handoff['title'],
                handoff.get('description'),
                handoff.get('success_criteria'),
                handoff.get('blockers'),
                handoff.get('working_directory'),
                json.dumps(handoff.get('recent_commands', [])),
                json.dumps(handoff.get('modified_files', [])),
                json.dumps(handoff.get('key_files', [])),
                json.dumps(handoff.get('synapse_messages', [])),
                json.dumps(handoff.get('session_bookmarks', [])),
                json.dumps(handoff.get('github_urls', [])),
                handoff.get('notes')
            ))
            conn.commit()
        return handoff['id']

    def get_handoff(self, handoff_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a handoff by ID.

        Args:
            handoff_id: The handoff ID

        Returns:
            Handoff dictionary or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = self._dict_factory
            cursor = conn.execute(
                "SELECT * FROM handoffs WHERE id = ?", (handoff_id,)
            )
            row = cursor.fetchone()
            if row:
                return self._deserialize_handoff(row)
            return None

    def update_handoff(self, handoff_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update a handoff record.

        Args:
            handoff_id: The handoff ID
            updates: Dictionary of fields to update

        Returns:
            True if updated, False if not found
        """
        updates['updated_at'] = datetime.now().isoformat()
        
        # Serialize JSON fields
        for field in ['recent_commands', 'modified_files', 'key_files',
                      'synapse_messages', 'session_bookmarks', 'github_urls']:
            if field in updates and isinstance(updates[field], list):
                updates[field] = json.dumps(updates[field])

        set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
        values = list(updates.values()) + [handoff_id]

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                f"UPDATE handoffs SET {set_clause} WHERE id = ?", values
            )
            conn.commit()
            return cursor.rowcount > 0

    def list_handoffs(
        self,
        status: Optional[str] = None,
        from_agent: Optional[str] = None,
        to_agent: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        List handoffs with optional filters.

        Args:
            status: Filter by status
            from_agent: Filter by source agent
            to_agent: Filter by target agent
            limit: Maximum number of results

        Returns:
            List of handoff dictionaries
        """
        conditions = []
        params = []

        if status:
            conditions.append("status = ?")
            params.append(status)
        if from_agent:
            conditions.append("from_agent = ?")
            params.append(from_agent.upper())
        if to_agent:
            conditions.append("(to_agent = ? OR to_agent = 'ANY')")
            params.append(to_agent.upper())

        where_clause = " AND ".join(conditions) if conditions else "1=1"
        params.append(limit)

        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = self._dict_factory
            cursor = conn.execute(
                f"""SELECT * FROM handoffs
                    WHERE {where_clause}
                    ORDER BY created_at DESC
                    LIMIT ?""",
                params
            )
            return [self._deserialize_handoff(row) for row in cursor.fetchall()]

    def search_handoffs(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Search handoffs by title, description, or files.

        Args:
            query: Search query
            limit: Maximum number of results

        Returns:
            List of matching handoff dictionaries
        """
        search_pattern = f"%{query}%"
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = self._dict_factory
            cursor = conn.execute(
                """SELECT * FROM handoffs
                   WHERE title LIKE ? OR description LIKE ?
                   OR key_files LIKE ? OR notes LIKE ?
                   ORDER BY created_at DESC
                   LIMIT ?""",
                (search_pattern, search_pattern, search_pattern, search_pattern, limit)
            )
            return [self._deserialize_handoff(row) for row in cursor.fetchall()]

    def get_stats(self) -> Dict[str, Any]:
        """
        Get handoff statistics.

        Returns:
            Dictionary with statistics
        """
        with sqlite3.connect(self.db_path) as conn:
            stats = {}

            # Total counts by status
            cursor = conn.execute(
                "SELECT status, COUNT(*) as count FROM handoffs GROUP BY status"
            )
            stats['by_status'] = dict(cursor.fetchall())

            # Counts by agent (created)
            cursor = conn.execute(
                "SELECT from_agent, COUNT(*) as count FROM handoffs GROUP BY from_agent"
            )
            stats['by_creator'] = dict(cursor.fetchall())

            # Counts by agent (received)
            cursor = conn.execute(
                "SELECT to_agent, COUNT(*) as count FROM handoffs GROUP BY to_agent"
            )
            stats['by_recipient'] = dict(cursor.fetchall())

            # Total
            cursor = conn.execute("SELECT COUNT(*) FROM handoffs")
            stats['total'] = cursor.fetchone()[0]

            # Recent activity (last 7 days)
            week_ago = (datetime.now() - timedelta(days=7)).isoformat()
            cursor = conn.execute(
                "SELECT COUNT(*) FROM handoffs WHERE created_at > ?",
                (week_ago,)
            )
            stats['last_7_days'] = cursor.fetchone()[0]

            return stats

    def archive_old_handoffs(self, days: int = ARCHIVE_DAYS) -> int:
        """
        Archive handoffs older than specified days.

        Args:
            days: Number of days to keep

        Returns:
            Number of handoffs archived (status changed to 'archived')
        """
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """UPDATE handoffs
                   SET status = 'archived', updated_at = ?
                   WHERE created_at < ? AND status IN ('completed', 'cancelled')""",
                (datetime.now().isoformat(), cutoff)
            )
            conn.commit()
            return cursor.rowcount

    def _deserialize_handoff(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Deserialize JSON fields in handoff record."""
        for field in ['recent_commands', 'modified_files', 'key_files',
                      'synapse_messages', 'session_bookmarks', 'github_urls']:
            if row.get(field):
                try:
                    row[field] = json.loads(row[field])
                except (json.JSONDecodeError, TypeError):
                    row[field] = []
            else:
                row[field] = []
        return row


# =============================================================================
# CONTEXT CAPTURE
# =============================================================================

class ContextCapture:
    """Capture current development context for handoff."""

    def __init__(self, working_dir: Path = None):
        """
        Initialize context capture.

        Args:
            working_dir: Working directory to capture. Defaults to cwd.
        """
        self.working_dir = working_dir or Path.cwd()

    def capture_working_directory(self) -> str:
        """Get current working directory."""
        return str(self.working_dir.resolve())

    def capture_recent_commands(self, limit: int = MAX_COMMAND_HISTORY) -> List[str]:
        """
        Capture recent shell commands from history.

        Args:
            limit: Maximum number of commands to capture

        Returns:
            List of recent commands
        """
        commands = []
        system = platform.system()

        try:
            if system == "Windows":
                # PowerShell history
                ps_history = Path.home() / "AppData/Roaming/Microsoft/Windows/PowerShell/PSReadLine/ConsoleHost_history.txt"
                if ps_history.exists():
                    with open(ps_history, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = f.readlines()
                        commands = [l.strip() for l in lines[-limit:] if l.strip()]
            else:
                # Bash history
                bash_history = Path.home() / ".bash_history"
                if bash_history.exists():
                    with open(bash_history, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = f.readlines()
                        commands = [l.strip() for l in lines[-limit:] if l.strip()]

                # Also try zsh history
                zsh_history = Path.home() / ".zsh_history"
                if zsh_history.exists() and not commands:
                    with open(zsh_history, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = f.readlines()
                        # Zsh history format: : timestamp:0;command
                        for line in lines[-limit:]:
                            if ';' in line:
                                commands.append(line.split(';', 1)[-1].strip())
                            elif line.strip():
                                commands.append(line.strip())

        except Exception as e:
            commands = [f"[Error reading history: {e}]"]

        return commands[-limit:]

    def capture_modified_files(self, minutes: int = 30) -> List[Dict[str, Any]]:
        """
        Capture files modified in the last N minutes.

        Args:
            minutes: Time window in minutes

        Returns:
            List of modified file info dictionaries
        """
        modified = []
        cutoff = datetime.now() - timedelta(minutes=minutes)

        try:
            for path in self.working_dir.rglob('*'):
                # Skip hidden directories and common non-source directories
                parts = path.parts
                skip_dirs = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', '.env'}
                if any(part in skip_dirs for part in parts):
                    continue

                if path.is_file():
                    try:
                        mtime = datetime.fromtimestamp(path.stat().st_mtime)
                        if mtime > cutoff:
                            modified.append({
                                'path': str(path.relative_to(self.working_dir)),
                                'modified': mtime.isoformat(),
                                'size': path.stat().st_size
                            })
                    except (OSError, ValueError):
                        pass

        except Exception:
            pass

        # Sort by modification time, most recent first
        modified.sort(key=lambda x: x['modified'], reverse=True)
        return modified[:20]  # Limit to 20 files

    def capture_git_status(self) -> Dict[str, Any]:
        """
        Capture git repository status if available.

        Returns:
            Dictionary with git status info
        """
        git_info = {
            'is_repo': False,
            'branch': None,
            'status': [],
            'recent_commits': []
        }

        try:
            # Check if in git repo
            result = subprocess.run(
                ['git', 'rev-parse', '--git-dir'],
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode != 0:
                return git_info

            git_info['is_repo'] = True

            # Get current branch
            result = subprocess.run(
                ['git', 'branch', '--show-current'],
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                timeout=5
            )
            git_info['branch'] = result.stdout.strip()

            # Get status
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                timeout=5
            )
            git_info['status'] = result.stdout.strip().split('\n') if result.stdout.strip() else []

            # Get recent commits
            result = subprocess.run(
                ['git', 'log', '--oneline', '-5'],
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                timeout=5
            )
            git_info['recent_commits'] = result.stdout.strip().split('\n') if result.stdout.strip() else []

        except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
            pass

        return git_info

    def capture_all(self) -> Dict[str, Any]:
        """
        Capture complete context.

        Returns:
            Dictionary with all captured context
        """
        return {
            'working_directory': self.capture_working_directory(),
            'recent_commands': self.capture_recent_commands(),
            'modified_files': self.capture_modified_files(),
            'git': self.capture_git_status(),
            'captured_at': datetime.now().isoformat(),
            'platform': platform.system()
        }


# =============================================================================
# HANDOFF CLASS
# =============================================================================

class AgentHandoff:
    """
    Main interface for AgentHandoff functionality.

    Example:
        >>> handoff = AgentHandoff()
        >>> hid = handoff.create("FORGE", "Fix BCH sidebar CSS")
        >>> handoff.show(hid)
        >>> handoff.pickup(hid)
    """

    def __init__(self, data_dir: Path = None, from_agent: str = "UNKNOWN"):
        """
        Initialize AgentHandoff.

        Args:
            data_dir: Directory for storing data
            from_agent: Name of the current agent
        """
        self.db = Database(data_dir)
        self.from_agent = from_agent.upper()

    def _generate_id(self) -> str:
        """Generate unique handoff ID."""
        import random
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Use microseconds, pid, and random number for uniqueness
        micro = datetime.now().microsecond
        rand = random.randint(0, 999999)
        random_hash = hashlib.md5(
            f"{timestamp}{os.getpid()}{micro}{rand}".encode()
        ).hexdigest()[:8]
        return f"ho_{timestamp}_{random_hash}"

    def create(
        self,
        to_agent: str,
        title: str,
        description: str = None,
        success_criteria: str = None,
        blockers: str = None,
        key_files: List[str] = None,
        priority: str = PRIORITY_NORMAL,
        capture_context: bool = True,
        working_dir: Path = None
    ) -> str:
        """
        Create a new handoff package.

        Args:
            to_agent: Target agent name
            title: Short task description
            description: Detailed context and requirements
            success_criteria: What 'done' looks like
            blockers: Known issues or dependencies
            key_files: List of critical file paths
            priority: Priority level (LOW, NORMAL, HIGH, URGENT)
            capture_context: Whether to auto-capture context
            working_dir: Working directory to capture

        Returns:
            The handoff ID

        Raises:
            ValueError: If required fields are missing
        """
        if not to_agent:
            raise ValueError("Target agent is required")
        if not title:
            raise ValueError("Task title is required")

        to_agent = to_agent.upper()
        if to_agent not in KNOWN_AGENTS:
            print(f"[!] Warning: '{to_agent}' is not a known Team Brain agent")

        handoff_id = self._generate_id()
        now = datetime.now().isoformat()

        handoff = {
            'id': handoff_id,
            'from_agent': self.from_agent,
            'to_agent': to_agent,
            'created_at': now,
            'updated_at': now,
            'status': STATUS_PENDING,
            'priority': priority.upper(),
            'title': title,
            'description': description,
            'success_criteria': success_criteria,
            'blockers': blockers,
            'key_files': key_files or [],
            'synapse_messages': [],
            'session_bookmarks': [],
            'github_urls': [],
            'notes': None
        }

        # Auto-capture context if requested
        if capture_context:
            ctx = ContextCapture(working_dir).capture_all()
            handoff['working_directory'] = ctx['working_directory']
            handoff['recent_commands'] = ctx['recent_commands']
            handoff['modified_files'] = ctx['modified_files']
        else:
            handoff['working_directory'] = str(Path.cwd())
            handoff['recent_commands'] = []
            handoff['modified_files'] = []

        self.db.create_handoff(handoff)
        return handoff_id

    def pickup(self, handoff_id: str) -> Optional[Dict[str, Any]]:
        """
        Pick up a handoff - marks as active and returns full context.

        Args:
            handoff_id: The handoff ID

        Returns:
            Handoff dictionary or None if not found

        Raises:
            ValueError: If handoff already picked up or completed
        """
        handoff = self.db.get_handoff(handoff_id)
        if not handoff:
            return None

        if handoff['status'] == STATUS_ACTIVE:
            print(f"[!] Warning: This handoff is already active")
        elif handoff['status'] in [STATUS_COMPLETED, STATUS_CANCELLED]:
            print(f"[!] Warning: This handoff is already {handoff['status']}")

        # Mark as active
        self.db.update_handoff(handoff_id, {
            'status': STATUS_ACTIVE,
            'notes': f"Picked up by agent at {datetime.now().isoformat()}"
        })

        return self.db.get_handoff(handoff_id)

    def show(self, handoff_id: str) -> Optional[Dict[str, Any]]:
        """
        Show handoff details without picking up.

        Args:
            handoff_id: The handoff ID

        Returns:
            Handoff dictionary or None if not found
        """
        return self.db.get_handoff(handoff_id)

    def complete(self, handoff_id: str, notes: str = None) -> bool:
        """
        Mark a handoff as completed.

        Args:
            handoff_id: The handoff ID
            notes: Optional completion notes

        Returns:
            True if completed, False if not found
        """
        updates = {'status': STATUS_COMPLETED}
        if notes:
            updates['notes'] = notes
        return self.db.update_handoff(handoff_id, updates)

    def cancel(self, handoff_id: str, reason: str = None) -> bool:
        """
        Cancel a handoff.

        Args:
            handoff_id: The handoff ID
            reason: Optional cancellation reason

        Returns:
            True if cancelled, False if not found
        """
        updates = {'status': STATUS_CANCELLED}
        if reason:
            updates['notes'] = f"Cancelled: {reason}"
        return self.db.update_handoff(handoff_id, updates)

    def list_handoffs(
        self,
        status: str = None,
        from_agent: str = None,
        to_agent: str = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        List handoffs with optional filters.

        Args:
            status: Filter by status
            from_agent: Filter by source agent
            to_agent: Filter by target agent
            limit: Maximum number of results

        Returns:
            List of handoff dictionaries
        """
        return self.db.list_handoffs(status, from_agent, to_agent, limit)

    def search(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Search handoffs by title, description, or files.

        Args:
            query: Search query
            limit: Maximum number of results

        Returns:
            List of matching handoff dictionaries
        """
        return self.db.search_handoffs(query, limit)

    def stats(self) -> Dict[str, Any]:
        """
        Get handoff statistics.

        Returns:
            Dictionary with statistics
        """
        return self.db.get_stats()

    def export_markdown(self, handoff_id: str) -> Optional[str]:
        """
        Export handoff to markdown format.

        Args:
            handoff_id: The handoff ID

        Returns:
            Markdown string or None if not found
        """
        handoff = self.db.get_handoff(handoff_id)
        if not handoff:
            return None

        md = []
        md.append(f"# Handoff: {handoff['title']}")
        md.append(f"\n**ID:** `{handoff['id']}`")
        md.append(f"**From:** {handoff['from_agent']} -> **To:** {handoff['to_agent']}")
        md.append(f"**Status:** {handoff['status']} | **Priority:** {handoff['priority']}")
        md.append(f"**Created:** {handoff['created_at']}")

        if handoff.get('description'):
            md.append(f"\n## Description\n\n{handoff['description']}")

        if handoff.get('success_criteria'):
            md.append(f"\n## Success Criteria\n\n{handoff['success_criteria']}")

        if handoff.get('blockers'):
            md.append(f"\n## Blockers\n\n{handoff['blockers']}")

        if handoff.get('working_directory'):
            md.append(f"\n## Working Directory\n\n`{handoff['working_directory']}`")

        if handoff.get('key_files'):
            md.append("\n## Key Files\n")
            for f in handoff['key_files']:
                md.append(f"- `{f}`")

        if handoff.get('modified_files'):
            md.append("\n## Recently Modified Files\n")
            for f in handoff['modified_files'][:10]:
                if isinstance(f, dict):
                    md.append(f"- `{f['path']}` (modified: {f['modified']})")
                else:
                    md.append(f"- `{f}`")

        if handoff.get('recent_commands'):
            md.append("\n## Recent Commands\n\n```bash")
            for cmd in handoff['recent_commands'][-10:]:
                md.append(cmd)
            md.append("```")

        if handoff.get('notes'):
            md.append(f"\n## Notes\n\n{handoff['notes']}")

        md.append(f"\n---\n*Exported by AgentHandoff at {datetime.now().isoformat()}*")

        return "\n".join(md)

    def archive_old(self, days: int = ARCHIVE_DAYS) -> int:
        """
        Archive handoffs older than specified days.

        Args:
            days: Number of days to keep

        Returns:
            Number of handoffs archived
        """
        return self.db.archive_old_handoffs(days)


# =============================================================================
# CLI INTERFACE
# =============================================================================

def format_handoff_short(handoff: Dict[str, Any]) -> str:
    """Format handoff for list display."""
    status_icons = {
        STATUS_PENDING: "[.]",
        STATUS_ACTIVE: "[>]",
        STATUS_COMPLETED: "[OK]",
        STATUS_CANCELLED: "[X]"
    }
    priority_icons = {
        PRIORITY_LOW: "",
        PRIORITY_NORMAL: "",
        PRIORITY_HIGH: "[!]",
        PRIORITY_URGENT: "[!!]"
    }
    icon = status_icons.get(handoff['status'], "[?]")
    pri = priority_icons.get(handoff['priority'], "")
    created = handoff['created_at'][:10]
    return (
        f"{icon} {handoff['id'][:20]}... {pri}"
        f"\n    {handoff['from_agent']} -> {handoff['to_agent']} | {created}"
        f"\n    {handoff['title'][:60]}"
    )


def format_handoff_full(handoff: Dict[str, Any]) -> str:
    """Format handoff for full display."""
    lines = []
    lines.append("=" * 70)
    lines.append(f"HANDOFF: {handoff['title']}")
    lines.append("=" * 70)
    lines.append(f"ID:       {handoff['id']}")
    lines.append(f"From:     {handoff['from_agent']}")
    lines.append(f"To:       {handoff['to_agent']}")
    lines.append(f"Status:   {handoff['status']}")
    lines.append(f"Priority: {handoff['priority']}")
    lines.append(f"Created:  {handoff['created_at']}")
    lines.append(f"Updated:  {handoff['updated_at']}")

    if handoff.get('description'):
        lines.append("-" * 70)
        lines.append("DESCRIPTION:")
        lines.append(handoff['description'])

    if handoff.get('success_criteria'):
        lines.append("-" * 70)
        lines.append("SUCCESS CRITERIA:")
        lines.append(handoff['success_criteria'])

    if handoff.get('blockers'):
        lines.append("-" * 70)
        lines.append("BLOCKERS:")
        lines.append(handoff['blockers'])

    if handoff.get('working_directory'):
        lines.append("-" * 70)
        lines.append(f"WORKING DIRECTORY: {handoff['working_directory']}")

    if handoff.get('key_files'):
        lines.append("-" * 70)
        lines.append("KEY FILES:")
        for f in handoff['key_files']:
            lines.append(f"  - {f}")

    if handoff.get('modified_files'):
        lines.append("-" * 70)
        lines.append("RECENTLY MODIFIED FILES:")
        for f in handoff['modified_files'][:10]:
            if isinstance(f, dict):
                lines.append(f"  - {f['path']} (modified: {f['modified'][:16]})")
            else:
                lines.append(f"  - {f}")

    if handoff.get('recent_commands'):
        lines.append("-" * 70)
        lines.append("RECENT COMMANDS:")
        for cmd in handoff['recent_commands'][-10:]:
            lines.append(f"  $ {cmd}")

    if handoff.get('notes'):
        lines.append("-" * 70)
        lines.append("NOTES:")
        lines.append(handoff['notes'])

    lines.append("=" * 70)
    return "\n".join(lines)


def cmd_create(args: argparse.Namespace) -> int:
    """Handle create command."""
    handoff = AgentHandoff(from_agent=args.agent)

    try:
        hid = handoff.create(
            to_agent=args.to,
            title=args.task,
            description=args.description,
            priority=args.priority,
            key_files=args.files.split(',') if args.files else None,
            capture_context=not args.no_context
        )
        print(f"[OK] Handoff created: {hid}")
        print(f"     From: {args.agent} -> To: {args.to}")
        print(f"     Task: {args.task}")
        if not args.no_context:
            print(f"     Context captured: working dir, recent commands, modified files")
        print(f"\n     Next agent: Run 'handoff pickup {hid}'")
        return 0
    except ValueError as e:
        print(f"[X] Error: {e}")
        return 1


def cmd_list(args: argparse.Namespace) -> int:
    """Handle list command."""
    handoff = AgentHandoff()
    status = args.status if args.status != "all" else None
    results = handoff.list_handoffs(
        status=status,
        from_agent=args.from_agent,
        to_agent=args.to_agent,
        limit=args.limit
    )

    if not results:
        print("[!] No handoffs found")
        return 0

    print(f"Found {len(results)} handoff(s):\n")
    for h in results:
        print(format_handoff_short(h))
        print()

    return 0


def cmd_show(args: argparse.Namespace) -> int:
    """Handle show command."""
    handoff = AgentHandoff()
    result = handoff.show(args.id)

    if not result:
        print(f"[X] Handoff not found: {args.id}")
        return 1

    print(format_handoff_full(result))
    return 0


def cmd_pickup(args: argparse.Namespace) -> int:
    """Handle pickup command."""
    handoff = AgentHandoff(from_agent=args.agent)
    result = handoff.pickup(args.id)

    if not result:
        print(f"[X] Handoff not found: {args.id}")
        return 1

    print(format_handoff_full(result))
    print("\n[OK] Handoff picked up - status set to 'active'")
    
    # Offer to change directory
    if result.get('working_directory'):
        wd = result['working_directory']
        print(f"\n[!] Working directory: {wd}")
        print(f"    Run: cd \"{wd}\"")

    return 0


def cmd_complete(args: argparse.Namespace) -> int:
    """Handle complete command."""
    handoff = AgentHandoff()
    if handoff.complete(args.id, notes=args.notes):
        print(f"[OK] Handoff completed: {args.id}")
        return 0
    else:
        print(f"[X] Handoff not found: {args.id}")
        return 1


def cmd_cancel(args: argparse.Namespace) -> int:
    """Handle cancel command."""
    handoff = AgentHandoff()
    if handoff.cancel(args.id, reason=args.reason):
        print(f"[OK] Handoff cancelled: {args.id}")
        return 0
    else:
        print(f"[X] Handoff not found: {args.id}")
        return 1


def cmd_search(args: argparse.Namespace) -> int:
    """Handle search command."""
    handoff = AgentHandoff()
    results = handoff.search(args.query, limit=args.limit)

    if not results:
        print(f"[!] No handoffs found matching: {args.query}")
        return 0

    print(f"Found {len(results)} handoff(s) matching '{args.query}':\n")
    for h in results:
        print(format_handoff_short(h))
        print()

    return 0


def cmd_export(args: argparse.Namespace) -> int:
    """Handle export command."""
    handoff = AgentHandoff()
    md = handoff.export_markdown(args.id)

    if not md:
        print(f"[X] Handoff not found: {args.id}")
        return 1

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(md, encoding='utf-8')
        print(f"[OK] Exported to: {output_path}")
    else:
        print(md)

    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    """Handle stats command."""
    handoff = AgentHandoff()
    stats = handoff.stats()

    print("=" * 50)
    print("AGENTHANDOFF STATISTICS")
    print("=" * 50)
    print(f"Total handoffs: {stats['total']}")
    print(f"Last 7 days: {stats['last_7_days']}")
    print()
    print("By Status:")
    for status, count in stats.get('by_status', {}).items():
        print(f"  {status}: {count}")
    print()
    print("Created by Agent:")
    for agent, count in stats.get('by_creator', {}).items():
        print(f"  {agent}: {count}")
    print()
    print("Assigned to Agent:")
    for agent, count in stats.get('by_recipient', {}).items():
        print(f"  {agent}: {count}")
    print("=" * 50)

    return 0


def cmd_archive(args: argparse.Namespace) -> int:
    """Handle archive command."""
    handoff = AgentHandoff()
    count = handoff.archive_old(days=args.days)
    print(f"[OK] Archived {count} old handoff(s)")
    return 0


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        prog='handoff',
        description='AgentHandoff - Seamless Context Transfer Between AI Agents',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  handoff create --to FORGE --task "Fix BCH sidebar CSS"
  handoff create --to CLIO --task "Review PR #42" --priority HIGH
  handoff list --to FORGE
  handoff list --status pending
  handoff pickup ho_20260123_abc123
  handoff show ho_20260123_abc123
  handoff complete ho_20260123_abc123 --notes "Done, merged to main"
  handoff search "BCH"
  handoff export ho_20260123_abc123 --output handoff.md
  handoff stats

For more information: https://github.com/DonkRonk17/AgentHandoff
"""
    )

    parser.add_argument('--version', action='version', version='AgentHandoff 1.0')
    parser.add_argument(
        '--agent', '-a', default=os.environ.get('AGENT_NAME', 'UNKNOWN'),
        help='Your agent name (default: $AGENT_NAME or UNKNOWN)'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Create command
    create_parser = subparsers.add_parser('create', help='Create a new handoff')
    create_parser.add_argument('--to', '-t', required=True, help='Target agent name')
    create_parser.add_argument('--task', required=True, help='Short task description')
    create_parser.add_argument('--description', '-d', help='Detailed description')
    create_parser.add_argument(
        '--priority', '-p', default='NORMAL',
        choices=['LOW', 'NORMAL', 'HIGH', 'URGENT'],
        help='Priority level'
    )
    create_parser.add_argument('--files', '-f', help='Key files (comma-separated)')
    create_parser.add_argument(
        '--no-context', action='store_true',
        help='Skip auto-capture of context'
    )

    # List command
    list_parser = subparsers.add_parser('list', help='List handoffs')
    list_parser.add_argument(
        '--status', '-s', default='all',
        choices=['all', 'pending', 'active', 'completed', 'cancelled'],
        help='Filter by status'
    )
    list_parser.add_argument('--from-agent', '--from', dest='from_agent', help='Filter by source agent')
    list_parser.add_argument('--to-agent', '--to', dest='to_agent', help='Filter by target agent')
    list_parser.add_argument('--limit', '-l', type=int, default=20, help='Maximum results')

    # Show command
    show_parser = subparsers.add_parser('show', help='Show handoff details')
    show_parser.add_argument('id', help='Handoff ID')

    # Pickup command
    pickup_parser = subparsers.add_parser('pickup', help='Pick up a handoff')
    pickup_parser.add_argument('id', help='Handoff ID')

    # Complete command
    complete_parser = subparsers.add_parser('complete', help='Mark handoff as completed')
    complete_parser.add_argument('id', help='Handoff ID')
    complete_parser.add_argument('--notes', '-n', help='Completion notes')

    # Cancel command
    cancel_parser = subparsers.add_parser('cancel', help='Cancel a handoff')
    cancel_parser.add_argument('id', help='Handoff ID')
    cancel_parser.add_argument('--reason', '-r', help='Cancellation reason')

    # Search command
    search_parser = subparsers.add_parser('search', help='Search handoffs')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--limit', '-l', type=int, default=20, help='Maximum results')

    # Export command
    export_parser = subparsers.add_parser('export', help='Export handoff to markdown')
    export_parser.add_argument('id', help='Handoff ID')
    export_parser.add_argument('--output', '-o', help='Output file path')

    # Stats command
    subparsers.add_parser('stats', help='Show handoff statistics')

    # Archive command
    archive_parser = subparsers.add_parser('archive', help='Archive old handoffs')
    archive_parser.add_argument(
        '--days', '-d', type=int, default=30,
        help='Archive completed/cancelled handoffs older than N days'
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Command dispatch
    commands = {
        'create': cmd_create,
        'list': cmd_list,
        'show': cmd_show,
        'pickup': cmd_pickup,
        'complete': cmd_complete,
        'cancel': cmd_cancel,
        'search': cmd_search,
        'export': cmd_export,
        'stats': cmd_stats,
        'archive': cmd_archive,
    }

    return commands[args.command](args)


if __name__ == '__main__':
    sys.exit(main())
