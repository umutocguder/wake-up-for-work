# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

import datetime
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import tempfile
import json

from src.wake_scheduler import WakeScheduler
from src.agent_watcher import AgentWatcher
from src.caffeinate_service import CaffeinateService
from scripts.backup import calculate_sha256, create_backup


class TestWakeScheduler(unittest.TestCase):
    """Test suite for WakeScheduler mechanics."""

    def setUp(self):
        self.scheduler = WakeScheduler(interval_seconds=18000)

    def test_calculate_next_wake_time(self):
        fixed_now = datetime.datetime(2026, 10, 29, 2, 0, 0)
        target = self.scheduler.calculate_next_wake_time(fixed_now)
        expected = datetime.datetime(2026, 10, 29, 7, 0, 0)
        self.assertEqual(target, expected)

    def test_format_pmset_datetime(self):
        dt = datetime.datetime(2026, 10, 29, 7, 30, 0)
        formatted = self.scheduler.format_pmset_datetime(dt)
        self.assertEqual(formatted, "10/29/26 07:30:00")

    @patch("subprocess.run")
    def test_schedule_next_wake_success(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stdout="Scheduled wake", stderr="")
        res = self.scheduler.schedule_next_wake(datetime.datetime(2026, 10, 29, 7, 0, 0))
        self.assertTrue(res["success"])
        self.assertEqual(res["target_time"], "10/29/26 07:00:00")

    @patch("subprocess.run")
    def test_schedule_next_wake_failure(self, mock_run):
        mock_run.return_value = MagicMock(returncode=1, stdout="", stderr="Permission denied")
        res = self.scheduler.schedule_next_wake(datetime.datetime(2026, 10, 29, 7, 0, 0))
        self.assertFalse(res["success"])
        self.assertEqual(res["error"], "Permission denied")


class TestAgentWatcher(unittest.TestCase):
    """Test suite for AgentWatcher and prompt continuation."""

    def setUp(self):
        self.watcher = AgentWatcher()

    def test_check_interrupted_tasks_empty(self):
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            tasks = self.watcher.check_interrupted_tasks(tmp_path)
            self.assertEqual(tasks, [])
        finally:
            tmp_path.unlink()

    def test_check_interrupted_tasks_with_payload(self):
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = Path(tmp.name)
            sample_data = [{"id": "task_1", "instruction": "Continue build"}]
            tmp_path.write_text(json.dumps(sample_data), encoding="utf-8")
        try:
            tasks = self.watcher.check_interrupted_tasks(tmp_path)
            self.assertEqual(len(tasks), 1)
            self.assertEqual(tasks[0]["id"], "task_1")
        finally:
            tmp_path.unlink()

    @patch("subprocess.run")
    def test_resume_openclaw_prompt(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stdout="Prompt resumed", stderr="")
        res = self.watcher.resume_openclaw_prompt("Resume execution")
        self.assertTrue(res["success"])


class TestCaffeinateService(unittest.TestCase):
    """Test suite for CaffeinateService."""

    @patch("subprocess.Popen")
    def test_caffeinate_lifecycle(self, mock_popen):
        mock_process = MagicMock()
        mock_process.poll.return_value = None
        mock_popen.return_value = mock_process

        service = CaffeinateService(duration_seconds=60)
        self.assertTrue(service.start_keep_awake())
        self.assertTrue(service.is_running())

        service.stop_keep_awake()
        mock_process.terminate.assert_called_once()


class TestBackupEngine(unittest.TestCase):
    """Test suite for backup and cryptographic hashing."""

    def test_calculate_sha256(self):
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"Wake Up For Work Cryptographic Signature")
            tmp_path = Path(tmp.name)

        try:
            checksum = calculate_sha256(tmp_path)
            self.assertEqual(len(checksum), 64)
        finally:
            tmp_path.unlink()

    def test_create_backup_lifecycle(self):
        with tempfile.TemporaryDirectory() as src_dir, tempfile.TemporaryDirectory() as dest_dir:
            src_path = Path(src_dir)
            dest_path = Path(dest_dir)

            test_file = src_path / "sample.py"
            test_file.write_text("print('test')", encoding="utf-8")

            meta = create_backup(src_path, dest_path, max_backups=2)
            self.assertIn("sha256", meta)
            self.assertTrue(meta["size_bytes"] > 0)
            self.assertTrue((dest_path / "backup_ledger.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
