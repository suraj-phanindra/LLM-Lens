"""APScheduler-based monitoring loop."""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from llmlens.core.logger import logger
from llmlens.services.monitoring_service import MonitoringService


scheduler = AsyncIOScheduler()
monitoring_service = MonitoringService()


async def monitoring_job():
    """Run all active query templates that are due."""
    await logger.ainfo("Monitoring job triggered")
    try:
        result = await monitoring_service.run_due_templates()
        await logger.ainfo("Monitoring job completed", **result)
    except Exception as e:
        await logger.aerror("Monitoring job failed", error=str(e))


def start_scheduler():
    """Start the background scheduler."""
    scheduler.add_job(
        monitoring_job,
        trigger=IntervalTrigger(hours=1),
        id="monitoring_loop",
        name="LLMLens Monitoring Loop",
        replace_existing=True,
    )
    scheduler.start()
    import asyncio
    loop = asyncio.get_event_loop()
    loop.create_task(logger.ainfo("Scheduler started"))


def stop_scheduler():
    """Stop the background scheduler."""
    if scheduler.running:
        scheduler.shutdown()
