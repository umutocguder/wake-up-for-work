# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

import datetime
import json
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.caffeinate_service import CaffeinateService
from src.agent_watcher import AgentWatcher
from src.wake_scheduler import WakeScheduler


def execute_wake_and_resume_cycle(data_dir: Path) -> dict:
    """Execute complete 5-hour wake cycle and resume pending prompts."""
    data_dir.mkdir(parents=True, exist_ok=True)
    caffeinate = CaffeinateService(duration_seconds=900)
    caffeinate.start_keep_awake()

    watcher = AgentWatcher()
    scheduler = WakeScheduler(interval_seconds=5 * 3600)

    # 1. Detect active agent processes
    active_processes = watcher.detect_active_agent_processes()

    # 2. Check pending/interrupted queue
    queue_file = data_dir / "pending_prompts.json"
    interrupted_tasks = watcher.check_interrupted_tasks(queue_file)

    resumed_tasks = []
    for task in interrupted_tasks:
        result = watcher.execute_continuation(task)
        resumed_tasks.append(result)

    # If queue was processed, clear it
    if interrupted_tasks:
        queue_file.write_text("[]", encoding="utf-8")

    # 3. Trigger OpenClaw prompt continuity check if running
    openclaw_status = watcher.resume_openclaw_prompt(
        message="System wake-up cycle: Check unfinished background tasks and continue execution."
    )

    # 4. Schedule next wake event in 5 hours
    wake_schedule = scheduler.schedule_next_wake()

    cycle_record = {
        "timestamp": datetime.datetime.now().isoformat(),
        "active_processes_count": len(active_processes),
        "resumed_tasks_count": len(resumed_tasks),
        "openclaw_notified": openclaw_status.get("success", False),
        "next_scheduled_wake": wake_schedule.get("target_time")
    }

    # Record in history ledger
    ledger = data_dir / "wake_cycles.jsonl"
    with open(ledger, "a", encoding="utf-8") as f:
        f.write(json.dumps(cycle_record) + "\n")

    caffeinate.stop_keep_awake()
    return cycle_record


if __name__ == "__main__":
    project_root = Path(__file__).parent.parent
    record = execute_wake_and_resume_cycle(project_root / "data")
    print(f"Wake cycle completed: {record}")
