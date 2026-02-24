"""Core agent that orchestrates news fetching, summarization, and reporting."""

import asyncio
import logging
from datetime import datetime

from src.news_fetcher import fetch_all_news
from src.report_writer import print_report, write_report
from src.summarizer import generate_briefing, generate_structured_recommendations

logger = logging.getLogger(__name__)


async def run_agent() -> None:
    """Execute a single run of the news agent pipeline."""
    start = datetime.now()
    logger.info("Agent run started at %s", start.isoformat())

    logger.info("Step 1/4: Fetching news articles...")
    articles = await fetch_all_news()
    logger.info("Collected %d articles", len(articles))

    if not articles:
        logger.warning("No articles found. The briefing will reflect this.")

    logger.info("Step 2/4: Generating briefing summary...")
    briefing = await generate_briefing(articles)

    logger.info("Step 3/4: Generating structured recommendations...")
    recommendations = await generate_structured_recommendations(articles)

    logger.info("Step 4/4: Writing report...")
    articles_data = [a.to_dict() for a in articles]
    report_path = write_report(briefing, recommendations, articles_data)

    print_report(briefing)

    elapsed = (datetime.now() - start).total_seconds()
    logger.info(
        "Agent run completed in %.1fs — report at %s", elapsed, report_path
    )


def run_agent_sync() -> None:
    """Synchronous wrapper for use by the scheduler."""
    asyncio.run(run_agent())
