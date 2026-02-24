"""APScheduler-based scheduler that triggers the agent daily at 8 AM PST."""

import logging

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from src.agent import run_agent_sync
from src.config import SCHEDULE_HOUR, SCHEDULE_MINUTE, SCHEDULE_TIMEZONE

logger = logging.getLogger(__name__)


def start_scheduler() -> None:
    """Start the blocking scheduler that runs the agent on a daily cron trigger."""
    scheduler = BlockingScheduler()

    trigger = CronTrigger(
        hour=SCHEDULE_HOUR,
        minute=SCHEDULE_MINUTE,
        timezone=SCHEDULE_TIMEZONE,
    )

    scheduler.add_job(
        run_agent_sync,
        trigger=trigger,
        id="daily_ai_web3_briefing",
        name="Daily AI & Web3 News Briefing",
        misfire_grace_time=3600,
    )

    logger.info(
        "Scheduler started — agent will run daily at %02d:%02d %s",
        SCHEDULE_HOUR,
        SCHEDULE_MINUTE,
        SCHEDULE_TIMEZONE,
    )
    print(
        f"Scheduler running. Next briefing at {SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} "
        f"{SCHEDULE_TIMEZONE}. Press Ctrl+C to stop."
    )

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped by user")
        scheduler.shutdown()
