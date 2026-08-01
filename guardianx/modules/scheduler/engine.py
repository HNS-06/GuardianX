import time
import threading
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Callable
from guardianx.theme import green, yellow, red, bright, dim


class ScheduledJob:
    def __init__(
        self,
        job_id: str,
        name: str,
        func: Callable,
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
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_loop, daemon=True
        )
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _run_loop(self):
        while not self._stop_event.is_set():
            if not self.enabled:
                time.sleep(1)
                continue

            if self.max_runs > 0 and self.run_count >= self.max_runs:
                break

            try:
                self.func()
                self.run_count += 1
                self.last_run = datetime.now()
                self.next_run = datetime.now() + timedelta(
                    seconds=self.interval_seconds
                )
            except Exception:
                pass

            time.sleep(self.interval_seconds)


class SchedulerEngine:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.jobs: Dict[str, ScheduledJob] = {}
        self.running = False

    def create_job(
        self,
        name: str,
        func: Callable,
        interval_seconds: int = 60,
        max_runs: int = 0,
    ) -> ScheduledJob:
        job_id = f"JOB-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        job = ScheduledJob(
            job_id=job_id,
            name=name,
            func=func,
            interval_seconds=interval_seconds,
            max_runs=max_runs,
        )
        self.jobs[job_id] = job
        return job

    def remove_job(self, job_id: str) -> bool:
        job = self.jobs.pop(job_id, None)
        if job:
            job.stop()
            return True
        return False

    def start_job(self, job_id: str):
        job = self.jobs.get(job_id)
        if job:
            job.enabled = True
            job.start()

    def stop_job(self, job_id: str):
        job = self.jobs.get(job_id)
        if job:
            job.enabled = False

    def start_all(self):
        self.running = True
        for job in self.jobs.values():
            if job.enabled:
                job.start()

    def stop_all(self):
        self.running = False
        for job in self.jobs.values():
            job.stop()

    def get_job_status(self) -> List[dict]:
        results = []
        for job_id, job in self.jobs.items():
            results.append({
                "job_id": job_id,
                "name": job.name,
                "enabled": job.enabled,
                "interval_seconds": job.interval_seconds,
                "run_count": job.run_count,
                "last_run": job.last_run.isoformat() if job.last_run else None,
                "next_run": job.next_run.isoformat() if job.next_run else None,
            })
        return results

    def render_scheduler_status(self):
        print(section("Scheduled Jobs"))
        print()
        if not self.jobs:
            print(dim("  No scheduled jobs configured."))
            return

        headers = ["Job ID", "Name", "Enabled", "Interval", "Runs", "Last Run"]
        rows = []
        for job_id, job in self.jobs.items():
            rows.append([
                job_id[:12],
                job.name[:18],
                green("YES") if job.enabled else red("NO"),
                f"{job.interval_seconds}s",
                str(job.run_count),
                job.last_run.strftime("%H:%M:%S") if job.last_run else "Never",
            ])
        print(table(headers, rows, [14, 20, 8, 10, 8, 18]))
        print()