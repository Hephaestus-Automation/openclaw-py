"""Tests for cron jobs module."""

import pytest

from openclaw.cron import CronError, CronScheduler, JobInfo


def mock_job():
    pass


class TestCronScheduler:
    @pytest.mark.asyncio
    async def test_init(self) -> None:
        scheduler = CronScheduler()
        assert not scheduler.is_running
        assert scheduler.job_count == 0

    @pytest.mark.asyncio
    async def test_start_shutdown(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()
        assert scheduler.is_running
        await scheduler.shutdown()
        assert not scheduler.is_running

    @pytest.mark.asyncio
    async def test_add_job_raises_when_not_started(self) -> None:
        scheduler = CronScheduler()
        with pytest.raises(CronError, match="Scheduler not started"):
            scheduler.add_job("test-job", "0 0 * * *", mock_job)

    @pytest.mark.asyncio
    async def test_add_job(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        job_info = scheduler.add_job("test-job", "0 0 * * *", mock_job)

        assert job_info.job_id == "test-job"
        assert scheduler.job_count == 1

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_add_duplicate_job_raises(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        scheduler.add_job("test-job", "0 0 * * *", mock_job)

        with pytest.raises(CronError, match="already exists"):
            scheduler.add_job("test-job", "0 0 * * *", mock_job)

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_add_job_invalid_cron(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        with pytest.raises(CronError, match="Invalid cron expression"):
            scheduler.add_job("test-job", "invalid", mock_job)

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_remove_job(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        scheduler.add_job("test-job", "0 0 * * *", mock_job)
        assert scheduler.job_count == 1

        scheduler.remove_job("test-job")
        assert scheduler.job_count == 0

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_remove_nonexistent_job_raises(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        with pytest.raises(CronError, match="not found"):
            scheduler.remove_job("nonexistent")

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_list_jobs(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        scheduler.add_job("job-1", "0 0 * * *", mock_job)
        scheduler.add_job("job-2", "0 12 * * *", mock_job)

        jobs = scheduler.list_jobs()
        assert len(jobs) == 2

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_list_jobs_when_not_started(self) -> None:
        scheduler = CronScheduler()
        jobs = scheduler.list_jobs()
        assert jobs == []

    @pytest.mark.asyncio
    async def test_get_job(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        scheduler.add_job("test-job", "0 0 * * *", mock_job)

        job_info = scheduler.get_job("test-job")
        assert job_info is not None
        assert job_info.job_id == "test-job"

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_get_nonexistent_job(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        job_info = scheduler.get_job("nonexistent")
        assert job_info is None

        await scheduler.shutdown()

    @pytest.mark.asyncio
    async def test_pause_resume_job(self) -> None:
        scheduler = CronScheduler()
        await scheduler.start()

        scheduler.add_job("test-job", "0 0 * * *", mock_job)

        scheduler.pause_job("test-job")
        scheduler.resume_job("test-job")

        await scheduler.shutdown()
