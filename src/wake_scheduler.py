# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

import datetime
import subprocess
from typing import Dict, Any, Optional


class WakeScheduler:
    """Manages automated macOS system wake schedules using pmset and launchd intervals."""

    DEFAULT_INTERVAL_HOURS = 5
    DEFAULT_INTERVAL_SECONDS = DEFAULT_INTERVAL_HOURS * 3600

    def __init__(self, interval_seconds: int = DEFAULT_INTERVAL_SECONDS):
        self.interval_seconds = interval_seconds

    def calculate_next_wake_time(self, base_time: Optional[datetime.datetime] = None) -> datetime.datetime:
        """Calculate the target wake timestamp given the current interval."""
        now = base_time or datetime.datetime.now()
        return now + datetime.timedelta(seconds=self.interval_seconds)

    def format_pmset_datetime(self, dt: datetime.datetime) -> str:
        """Format a datetime object into pmset schedule string (MM/dd/yy HH:mm:ss)."""
        return dt.strftime("%m/%d/%y %H:%M:%S")

    def schedule_next_wake(self, target_time: Optional[datetime.datetime] = None) -> Dict[str, Any]:
        """Schedule the next wake event using macOS pmset."""
        wake_dt = target_time or self.calculate_next_wake_time()
        time_str = self.format_pmset_datetime(wake_dt)

        cmd = ["sudo", "pmset", "schedule", "wake", time_str]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            success = result.returncode == 0
            return {
                "success": success,
                "target_time": time_str,
                "timestamp_iso": wake_dt.isoformat(),
                "output": result.stdout.strip(),
                "error": result.stderr.strip() if not success else None
            }
        except Exception as exc:
            return {
                "success": False,
                "target_time": time_str,
                "timestamp_iso": wake_dt.isoformat(),
                "error": str(exc)
            }

    def list_scheduled_events(self) -> str:
        """Retrieve active power management schedules from pmset."""
        try:
            result = subprocess.run(["pmset", "-g", "sched"], capture_output=True, text=True, check=False)
            return result.stdout.strip()
        except Exception as exc:
            return f"Error reading schedules: {exc}"
