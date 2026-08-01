from datetime import datetime, timedelta
from typing import Optional
from threading import Event


class ScheduledJob:
    def __init__(
        self,
        job_id: str,
        name: str,
        func,
        interval_seconds: int = 60,
        enabled: bool = True,
        max_runs: int = 0,
    ):
        self.job_id = job_id
        self.name = name
        self.func = func
        self.interval_seconds = interval_seconds
        self.enabled = enabled
        self.max_runs = max_runs
        self.run_count = 0
        self.last_run: Optional[datetime] = None
        self.next_run: Optional[datetime] = None
        self._stop_event = Event()
        self._thread: Optional[object] = None

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "name": self.name,
            "enabled": self.enabled,
            "interval_seconds": self.interval_seconds,
            "run_count": self.run_count,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "next_run": self.next_run.isoformat() if self.next_run else None,
        }