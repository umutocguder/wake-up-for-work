# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

import subprocess
import time
from typing import Optional


class CaffeinateService:
    """Manages system awake assertions during agent task executions."""

    def __init__(self, duration_seconds: int = 600):
        self.duration_seconds = duration_seconds
        self.process: Optional[subprocess.Popen] = None

    def start_keep_awake(self) -> bool:
        """Start caffeinate process asserting user activity and display wakefulness."""
        if self.process and self.process.poll() is None:
            return True

        try:
            # -d: Create display assertion; -i: Create idle assertion; -m: Create disk assertion; -u: Declare user activity
            cmd = ["caffeinate", "-dims", "-t", str(self.duration_seconds)]
            self.process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception:
            return False

    def stop_keep_awake(self) -> None:
        """Terminate active caffeinate assertion."""
        if self.process and self.process.poll() is None:
            try:
                self.process.terminate()
                self.process.wait(timeout=2)
            except Exception:
                try:
                    self.process.kill()
                except Exception:
                    pass
            finally:
                self.process = None

    def is_running(self) -> bool:
        """Check if keep-awake process is actively running."""
        return self.process is not None and self.process.poll() is None
