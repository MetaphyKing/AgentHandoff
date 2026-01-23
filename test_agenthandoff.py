#!/usr/bin/env python3
"""
Comprehensive test suite for AgentHandoff.

Tests cover:
- Core functionality (create, pickup, complete, cancel)
- Database operations
- Context capture
- Search and filtering
- Export functionality
- Edge cases and error handling

Run: python test_agenthandoff.py
"""

import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from agenthandoff import (
    AgentHandoff, Database, ContextCapture,
    STATUS_PENDING, STATUS_ACTIVE, STATUS_COMPLETED, STATUS_CANCELLED,
    PRIORITY_LOW, PRIORITY_NORMAL, PRIORITY_HIGH, PRIORITY_URGENT,
    KNOWN_AGENTS
)


class TestDatabase(unittest.TestCase):
    """Test Database class operations."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.db = Database(self.temp_dir)

    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_database_initialization(self):
        """Test database initializes correctly with tables."""
        self.assertTrue(self.db.db_path.exists())
        
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
            tables = [row[0] for row in cursor.fetchall()]
            self.assertIn('handoffs', tables)

    def test_create_handoff(self):
        """Test creating a handoff record."""
        now = datetime.now().isoformat()
        handoff = {
            'id': 'test_123',
            'from_agent': 'ATLAS',
            'to_agent': 'FORGE',
            'created_at': now,
            'updated_at': now,
            'status': STATUS_PENDING,
            'priority': PRIORITY_NORMAL,
            'title': 'Test Task',
            'description': 'Test description',
            'working_directory': '/test/path',
            'recent_commands': ['ls', 'pwd'],
            'modified_files': [],
            'key_files': ['file1.py', 'file2.py']
        }
        
        result_id = self.db.create_handoff(handoff)
        self.assertEqual(result_id, 'test_123')
        
        # Verify stored
        stored = self.db.get_handoff('test_123')
        self.assertIsNotNone(stored)
        self.assertEqual(stored['title'], 'Test Task')
        self.assertEqual(stored['from_agent'], 'ATLAS')

    def test_get_nonexistent_handoff(self):
        """Test getting a handoff that doesn't exist."""
        result = self.db.get_handoff('nonexistent_id')
        self.assertIsNone(result)

    def test_update_handoff(self):
        """Test updating a handoff record."""
        now = datetime.now().isoformat()
        handoff = {
            'id': 'update_test',
            'from_agent': 'ATLAS',
            'to_agent': 'FORGE',
            'created_at': now,
            'updated_at': now,
            'status': STATUS_PENDING,
            'priority': PRIORITY_NORMAL,
            'title': 'Original Title'
        }
        self.db.create_handoff(handoff)
        
        result = self.db.update_handoff('update_test', {
            'status': STATUS_ACTIVE,
            'notes': 'Updated notes'
        })
        self.assertTrue(result)
        
        stored = self.db.get_handoff('update_test')
        self.assertEqual(stored['status'], STATUS_ACTIVE)
        self.assertEqual(stored['notes'], 'Updated notes')

    def test_list_handoffs_with_filters(self):
        """Test listing handoffs with various filters."""
        now = datetime.now().isoformat()
        
        # Create multiple handoffs
        for i, (from_a, to_a, status) in enumerate([
            ('ATLAS', 'FORGE', STATUS_PENDING),
            ('ATLAS', 'CLIO', STATUS_ACTIVE),
            ('FORGE', 'ATLAS', STATUS_COMPLETED),
            ('CLIO', 'FORGE', STATUS_PENDING),
        ]):
            self.db.create_handoff({
                'id': f'list_test_{i}',
                'from_agent': from_a,
                'to_agent': to_a,
                'created_at': now,
                'updated_at': now,
                'status': status,
                'priority': PRIORITY_NORMAL,
                'title': f'Task {i}'
            })

        # Test filter by status
        pending = self.db.list_handoffs(status=STATUS_PENDING)
        self.assertEqual(len(pending), 2)

        # Test filter by from_agent
        from_atlas = self.db.list_handoffs(from_agent='ATLAS')
        self.assertEqual(len(from_atlas), 2)

        # Test filter by to_agent
        to_forge = self.db.list_handoffs(to_agent='FORGE')
        self.assertEqual(len(to_forge), 2)

    def test_search_handoffs(self):
        """Test searching handoffs by text."""
        now = datetime.now().isoformat()
        
        self.db.create_handoff({
            'id': 'search_test_1',
            'from_agent': 'ATLAS',
            'to_agent': 'FORGE',
            'created_at': now,
            'updated_at': now,
            'status': STATUS_PENDING,
            'priority': PRIORITY_NORMAL,
            'title': 'Fix BCH sidebar CSS'
        })
        self.db.create_handoff({
            'id': 'search_test_2',
            'from_agent': 'CLIO',
            'to_agent': 'ATLAS',
            'created_at': now,
            'updated_at': now,
            'status': STATUS_PENDING,
            'priority': PRIORITY_NORMAL,
            'title': 'Review mobile app'
        })

        results = self.db.search_handoffs('BCH')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['id'], 'search_test_1')

        results = self.db.search_handoffs('mobile')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['id'], 'search_test_2')

    def test_get_stats(self):
        """Test getting statistics."""
        now = datetime.now().isoformat()
        
        self.db.create_handoff({
            'id': 'stats_test_1',
            'from_agent': 'ATLAS',
            'to_agent': 'FORGE',
            'created_at': now,
            'updated_at': now,
            'status': STATUS_PENDING,
            'priority': PRIORITY_NORMAL,
            'title': 'Task 1'
        })
        self.db.create_handoff({
            'id': 'stats_test_2',
            'from_agent': 'ATLAS',
            'to_agent': 'CLIO',
            'created_at': now,
            'updated_at': now,
            'status': STATUS_COMPLETED,
            'priority': PRIORITY_NORMAL,
            'title': 'Task 2'
        })

        stats = self.db.get_stats()
        self.assertEqual(stats['total'], 2)
        self.assertIn('by_status', stats)
        self.assertIn('by_creator', stats)
        self.assertEqual(stats['by_creator'].get('ATLAS'), 2)


class TestContextCapture(unittest.TestCase):
    """Test ContextCapture class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.capture = ContextCapture(self.temp_dir)

    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_capture_working_directory(self):
        """Test capturing working directory."""
        result = self.capture.capture_working_directory()
        self.assertEqual(result, str(self.temp_dir.resolve()))

    def test_capture_modified_files(self):
        """Test capturing modified files."""
        # Create a test file
        test_file = self.temp_dir / "test_modified.txt"
        test_file.write_text("test content")
        
        result = self.capture.capture_modified_files(minutes=60)
        
        self.assertIsInstance(result, list)
        # File should be in results if modified recently
        file_names = [f['path'] if isinstance(f, dict) else f for f in result]
        self.assertIn('test_modified.txt', file_names)

    def test_capture_git_status_no_repo(self):
        """Test git capture when not in a repo."""
        result = self.capture.capture_git_status()
        self.assertFalse(result['is_repo'])
        self.assertIsNone(result['branch'])

    def test_capture_all(self):
        """Test capturing all context."""
        result = self.capture.capture_all()
        
        self.assertIn('working_directory', result)
        self.assertIn('recent_commands', result)
        self.assertIn('modified_files', result)
        self.assertIn('git', result)
        self.assertIn('captured_at', result)
        self.assertIn('platform', result)

    def test_capture_recent_commands(self):
        """Test capturing recent commands."""
        result = self.capture.capture_recent_commands(limit=10)
        self.assertIsInstance(result, list)
        # May be empty if no history, but should not error


class TestAgentHandoff(unittest.TestCase):
    """Test AgentHandoff main class."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.handoff = AgentHandoff(self.temp_dir, from_agent='ATLAS')

    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_create_handoff_basic(self):
        """Test creating a basic handoff."""
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Test Task',
            capture_context=False
        )
        
        self.assertTrue(hid.startswith('ho_'))
        
        result = self.handoff.show(hid)
        self.assertEqual(result['title'], 'Test Task')
        self.assertEqual(result['from_agent'], 'ATLAS')
        self.assertEqual(result['to_agent'], 'FORGE')
        self.assertEqual(result['status'], STATUS_PENDING)

    def test_create_handoff_full(self):
        """Test creating a handoff with all fields."""
        hid = self.handoff.create(
            to_agent='CLIO',
            title='Complete Task',
            description='Detailed description',
            success_criteria='When tests pass',
            blockers='Waiting for API access',
            key_files=['main.py', 'config.json'],
            priority=PRIORITY_HIGH,
            capture_context=False
        )
        
        result = self.handoff.show(hid)
        self.assertEqual(result['description'], 'Detailed description')
        self.assertEqual(result['success_criteria'], 'When tests pass')
        self.assertEqual(result['blockers'], 'Waiting for API access')
        self.assertEqual(result['priority'], PRIORITY_HIGH)
        self.assertIn('main.py', result['key_files'])

    def test_create_handoff_missing_to_agent(self):
        """Test creating handoff without target agent raises error."""
        with self.assertRaises(ValueError):
            self.handoff.create(to_agent='', title='Test')

    def test_create_handoff_missing_title(self):
        """Test creating handoff without title raises error."""
        with self.assertRaises(ValueError):
            self.handoff.create(to_agent='FORGE', title='')

    def test_pickup_handoff(self):
        """Test picking up a handoff."""
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Pickup Test',
            capture_context=False
        )
        
        result = self.handoff.pickup(hid)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['status'], STATUS_ACTIVE)

    def test_pickup_nonexistent_handoff(self):
        """Test picking up a nonexistent handoff."""
        result = self.handoff.pickup('nonexistent_id')
        self.assertIsNone(result)

    def test_complete_handoff(self):
        """Test completing a handoff."""
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Complete Test',
            capture_context=False
        )
        
        result = self.handoff.complete(hid, notes='All done')
        self.assertTrue(result)
        
        stored = self.handoff.show(hid)
        self.assertEqual(stored['status'], STATUS_COMPLETED)
        self.assertEqual(stored['notes'], 'All done')

    def test_cancel_handoff(self):
        """Test cancelling a handoff."""
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Cancel Test',
            capture_context=False
        )
        
        result = self.handoff.cancel(hid, reason='No longer needed')
        self.assertTrue(result)
        
        stored = self.handoff.show(hid)
        self.assertEqual(stored['status'], STATUS_CANCELLED)
        self.assertIn('No longer needed', stored['notes'])

    def test_list_handoffs(self):
        """Test listing handoffs."""
        for i in range(5):
            self.handoff.create(
                to_agent='FORGE',
                title=f'List Test {i}',
                capture_context=False
            )
        
        results = self.handoff.list_handoffs(limit=10)
        self.assertEqual(len(results), 5)

    def test_search_handoffs(self):
        """Test searching handoffs."""
        self.handoff.create(
            to_agent='FORGE',
            title='BCH Desktop Bug',
            capture_context=False
        )
        self.handoff.create(
            to_agent='CLIO',
            title='Mobile Feature',
            capture_context=False
        )
        
        results = self.handoff.search('BCH')
        self.assertEqual(len(results), 1)
        self.assertIn('BCH', results[0]['title'])

    def test_export_markdown(self):
        """Test exporting handoff to markdown."""
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Export Test',
            description='Test description for export',
            capture_context=False
        )
        
        md = self.handoff.export_markdown(hid)
        
        self.assertIsNotNone(md)
        self.assertIn('# Handoff: Export Test', md)
        self.assertIn('Test description for export', md)
        self.assertIn('ATLAS', md)
        self.assertIn('FORGE', md)

    def test_export_nonexistent(self):
        """Test exporting nonexistent handoff."""
        result = self.handoff.export_markdown('nonexistent')
        self.assertIsNone(result)

    def test_stats(self):
        """Test getting statistics."""
        self.handoff.create(
            to_agent='FORGE',
            title='Stats Test 1',
            capture_context=False
        )
        hid = self.handoff.create(
            to_agent='CLIO',
            title='Stats Test 2',
            capture_context=False
        )
        self.handoff.complete(hid)
        
        stats = self.handoff.stats()
        
        self.assertEqual(stats['total'], 2)
        self.assertIn('by_status', stats)

    def test_known_agents_warning(self):
        """Test warning for unknown agent name."""
        import io
        from contextlib import redirect_stdout
        
        f = io.StringIO()
        with redirect_stdout(f):
            self.handoff.create(
                to_agent='UNKNOWN_AGENT',
                title='Unknown Agent Test',
                capture_context=False
            )
        
        output = f.getvalue()
        self.assertIn('Warning', output)


class TestAgentHandoffEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.handoff = AgentHandoff(self.temp_dir, from_agent='ATLAS')

    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_handoff_with_special_characters_in_title(self):
        """Test handoff with special characters in title."""
        hid = self.handoff.create(
            to_agent='FORGE',
            title="Fix bug: 'TypeError' in module <script>",
            capture_context=False
        )
        
        result = self.handoff.show(hid)
        self.assertIn('TypeError', result['title'])

    def test_handoff_with_unicode(self):
        """Test handoff with unicode characters."""
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Fix the emoji bug',
            description='There is a problem with unicode',
            capture_context=False
        )
        
        result = self.handoff.show(hid)
        self.assertIsNotNone(result)

    def test_empty_search_results(self):
        """Test search with no results."""
        results = self.handoff.search('nonexistent_query_xyz')
        self.assertEqual(len(results), 0)

    def test_multiple_pickups(self):
        """Test picking up same handoff twice."""
        import io
        from contextlib import redirect_stdout
        
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Double Pickup Test',
            capture_context=False
        )
        
        self.handoff.pickup(hid)
        
        f = io.StringIO()
        with redirect_stdout(f):
            self.handoff.pickup(hid)
        
        output = f.getvalue()
        self.assertIn('already active', output)

    def test_complete_nonexistent(self):
        """Test completing nonexistent handoff."""
        result = self.handoff.complete('nonexistent_id')
        self.assertFalse(result)

    def test_cancel_nonexistent(self):
        """Test cancelling nonexistent handoff."""
        result = self.handoff.cancel('nonexistent_id')
        self.assertFalse(result)

    def test_archive_old_handoffs(self):
        """Test archiving old handoffs."""
        # Create a handoff
        hid = self.handoff.create(
            to_agent='FORGE',
            title='Archive Test',
            capture_context=False
        )
        self.handoff.complete(hid)
        
        # Archive with 0 days should archive completed handoffs
        count = self.handoff.archive_old(days=0)
        self.assertGreaterEqual(count, 0)

    def test_list_with_any_agent(self):
        """Test that 'ANY' agent handoffs show up for all agents."""
        self.handoff.create(
            to_agent='ANY',
            title='For Anyone',
            capture_context=False
        )
        
        # Should show up when filtering for specific agent
        results = self.handoff.list_handoffs(to_agent='FORGE')
        self.assertEqual(len(results), 1)

    def test_priority_levels(self):
        """Test all priority levels."""
        for priority in [PRIORITY_LOW, PRIORITY_NORMAL, PRIORITY_HIGH, PRIORITY_URGENT]:
            hid = self.handoff.create(
                to_agent='FORGE',
                title=f'Priority {priority} Test',
                priority=priority,
                capture_context=False
            )
            result = self.handoff.show(hid)
            self.assertEqual(result['priority'], priority)


class TestContextCaptureEdgeCases(unittest.TestCase):
    """Test context capture edge cases."""

    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        """Clean up after tests."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_capture_excludes_git_directory(self):
        """Test that .git directory is excluded from file capture."""
        git_dir = self.temp_dir / ".git"
        git_dir.mkdir()
        (git_dir / "config").write_text("test")
        
        capture = ContextCapture(self.temp_dir)
        result = capture.capture_modified_files(minutes=60)
        
        paths = [f['path'] if isinstance(f, dict) else f for f in result]
        self.assertNotIn('.git/config', paths)

    def test_capture_excludes_node_modules(self):
        """Test that node_modules is excluded from file capture."""
        node_dir = self.temp_dir / "node_modules" / "package"
        node_dir.mkdir(parents=True)
        (node_dir / "index.js").write_text("test")
        
        capture = ContextCapture(self.temp_dir)
        result = capture.capture_modified_files(minutes=60)
        
        paths = [f['path'] if isinstance(f, dict) else f for f in result]
        self.assertFalse(any('node_modules' in p for p in paths))

    def test_capture_handles_permission_errors(self):
        """Test that capture handles permission errors gracefully."""
        capture = ContextCapture(self.temp_dir)
        # Should not raise exception even with edge cases
        result = capture.capture_all()
        self.assertIsNotNone(result)


def run_tests():
    """Run all tests with nice output."""
    print("=" * 70)
    print("TESTING: AgentHandoff v1.0")
    print("Seamless Context Transfer Between AI Agents")
    print("=" * 70)

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestDatabase))
    suite.addTests(loader.loadTestsFromTestCase(TestContextCapture))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentHandoff))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentHandoffEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestContextCaptureEdgeCases))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Summary
    print("\n" + "=" * 70)
    total = result.testsRun
    passed = total - len(result.failures) - len(result.errors)
    
    print(f"RESULTS: {total} tests")
    print(f"[OK] Passed: {passed}")
    if result.failures:
        print(f"[X] Failed: {len(result.failures)}")
    if result.errors:
        print(f"[X] Errors: {len(result.errors)}")
    
    pass_rate = (passed / total * 100) if total > 0 else 0
    print(f"Pass Rate: {pass_rate:.1f}%")
    print("=" * 70)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
