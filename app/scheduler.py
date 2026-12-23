from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config import settings


def start_scheduler(job_coro_factory) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="America/Argentina/Buenos_Aires")
    scheduler.add_job(
        job_coro_factory,
        trigger="cron",
        hour=settings.etl_cron_hour,
        minute=0,
        id="bcra_daily_etl",
        replace_existing=True,
    )
    scheduler.start()
    return scheduler


def stop_scheduler(scheduler: AsyncIOScheduler) -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
