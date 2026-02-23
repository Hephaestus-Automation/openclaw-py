"""Cron jobs module using APScheduler."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, Callable

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from openclaw.infra.errors import RuntimeError


class CronError(RuntimeError):
    """Cron-related error."""

    def __init__(self, message: str = "Cron error") -> None:
        super().__init__(message)


@dataclass
class JobInfo:
    """Information about a scheduled job."""

    job_id: str
    cron_expr: str
    func_name: str
    next_run_time: str | None = None


class CronScheduler:
    """Scheduler for cron jobs using APScheduler."""

    def __init__(self) -> None:
        self._scheduler: AsyncIOScheduler | None = None
        self._jobs: dict[str, Any] = {}

    async def start(self) -> None:
        """Start the scheduler."""
        if self._scheduler is None:
            self._scheduler = AsyncIOScheduler()
            self._scheduler.start()

    async def shutdown(self) -> None:
        """Shutdown the scheduler."""
        if self._scheduler:
            self._scheduler.shutdown()
            self._scheduler = None
            self._jobs.clear()

    def add_job(
        self,
        job_id: str,
        cron_expr: str,
        func: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> JobInfo:
        """Add a new cron job.

        Args:
            job_id: Unique identifier for the job
            cron_expr: Cron expression (e.g., "0 0 * * *" for daily at midnight)
            func: Function to execute
            *args: Arguments to pass to the function
            **kwargs: Keyword arguments to pass to the function

        Returns:
            JobInfo with job details
        """
        if self._scheduler is None:
            raise CronError("Scheduler not started")

        if job_id in self._jobs:
            raise CronError(f"Job {job_id} already exists")

        try:
            trigger = CronTrigger.from_crontab(cron_expr)
        except ValueError as e:
            raise CronError(f"Invalid cron expression: {e}")

        job = self._scheduler.add_job(
            func,
            trigger=trigger,
            args=args,
            kwargs=kwargs,
            id=job_id,
            replace_existing=True,
        )
        self._jobs[job_id] = job

        next_run = job.next_run_time.isoformat() if job.next_run_time else None
        return JobInfo(
            job_id=job_id,
            cron_expr=cron_expr,
            func_name=func.__name__,
            next_run_time=next_run,
        )

    def remove_job(self, job_id: str) -> None:
        """Remove a scheduled job."""
        if self._scheduler is None:
            raise CronError("Scheduler not started")

        if job_id not in self._jobs:
            raise CronError(f"Job {job_id} not found")

        self._scheduler.remove_job(job_id)
        del self._jobs[job_id]

    def list_jobs(self) -> list[JobInfo]:
        """List all scheduled jobs."""
        if self._scheduler is None:
            return []

        jobs = []
        for job_id, job in self._jobs.items():
            next_run = job.next_run_time.isoformat() if job.next_run_time else None
            jobs.append(JobInfo(
                job_id=job_id,
                cron_expr=str(job.trigger),
                func_name=job.func.__name__ if job.func else "unknown",
                next_run_time=next_run,
            ))
        return jobs

    def get_job(self, job_id: str) -> JobInfo | None:
        """Get information about a specific job."""
        job = self._jobs.get(job_id)
        if not job:
            return None

        next_run = job.next_run_time.isoformat() if job.next_run_time else None
        return JobInfo(
            job_id=job_id,
            cron_expr=str(job.trigger),
            func_name=job.func.__name__ if job.func else "unknown",
            next_run_time=next_run,
        )

    def pause_job(self, job_id: str) -> None:
        """Pause a scheduled job."""
        if self._scheduler is None:
            raise CronError("Scheduler not started")

        if job_id not in self._jobs:
            raise CronError(f"Job {job_id} not found")

        self._scheduler.pause_job(job_id)

    def resume_job(self, job_id: str) -> None:
        """Resume a paused job."""
        if self._scheduler is None:
            raise CronError("Scheduler not started")

        if job_id not in self._jobs:
            raise CronError(f"Job {job_id} not found")

        self._scheduler.resume_job(job_id)

    @property
    def is_running(self) -> bool:
        """Whether the scheduler is running."""
        return self._scheduler is not None and self._scheduler.running

    @property
    def job_count(self) -> int:
        """Number of scheduled jobs."""
        return len(self._jobs)
