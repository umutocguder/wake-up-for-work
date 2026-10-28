# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

import json
import os
import subprocess
from pathlib import Path
from typing import Dict, List, Any


class AgentWatcher:
    """Monitors running and pending AI agent sessions (Claude Code, OpenClaw, Gemini)."""

    def __init__(self, workspace_root: Path = Path("/Users/umut/mycodespaces")):
        self.workspace_root = workspace_root

    def detect_active_agent_processes(self) -> List[Dict[str, Any]]:
        """Identify currently running AI CLI process instances."""
        active = []
        process_patterns = ["claude", "openclaw", "gemini", "cline"]

        try:
            cmd = ["pgrep", "-fl", "|".join(process_patterns)]
            output = subprocess.run(
                "pgrep -fl 'claude|openclaw|gemini|cline' || true",
                shell=True,
                capture_output=True,
                text=True
            ).stdout.strip()

            if output:
                for line in output.splitlines():
                    parts = line.split(" ", 1)
                    if len(parts) == 2:
                        pid, command = parts
                        active.append({"pid": int(pid), "command": command})
        except Exception:
            pass

        return active

    def check_interrupted_tasks(self, queue_file: Path) -> List[Dict[str, Any]]:
        """Check persistent task queue for pending or interrupted prompt instructions."""
        if not queue_file.exists():
            return []

        try:
            content = queue_file.read_text(encoding="utf-8").strip()
            if not content:
                return []
            return json.loads(content)
        except Exception:
            return []

    def resume_openclaw_prompt(self, message: str = "Continue and resume pending task") -> Dict[str, Any]:
        """Trigger OpenClaw agent to resume interrupted prompt execution."""
        cmd = ["openclaw", "agent", "--message", message]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            return {
                "success": res.returncode == 0,
                "output": res.stdout.strip()[:500],
                "error": res.stderr.strip() if res.returncode != 0 else None
            }
        except Exception as exc:
            return {
                "success": False,
                "error": str(exc)
            }

    def execute_continuation(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute continuation for a specific tracked task."""
        project_dir = task.get("project_dir")
        instruction = task.get("instruction", "Continue where you left off.")

        if project_dir and os.path.isdir(project_dir):
            cmd = f"cd '{project_dir}' && claude -p '{instruction}'"
            try:
                res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=180)
                return {
                    "task_id": task.get("id"),
                    "success": res.returncode == 0,
                    "output": res.stdout.strip()[:500],
                    "error": res.stderr.strip() if res.returncode != 0 else None
                }
            except Exception as exc:
                return {"task_id": task.get("id"), "success": False, "error": str(exc)}

        return {"task_id": task.get("id"), "success": False, "error": "Invalid project directory"}
