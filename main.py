#!/usr/bin/env python3
"""
AI & Web3 Daily News Agent

Entry point supporting two modes:
  - run     : Execute the agent once immediately
  - schedule: Start the scheduler (runs daily at 8 AM PST)
"""

import argparse
import asyncio
import logging
import sys

from src.config import LOG_LEVEL


def setup_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI & Web3 Daily News Agent",
    )
    parser.add_argument(
        "mode",
        choices=["run", "schedule"],
        nargs="?",
        default="run",
        help=(
            '"run" to execute the agent once immediately (default), '
            '"schedule" to start the daily 8 AM PST scheduler'
        ),
    )
    args = parser.parse_args()

    setup_logging()

    if args.mode == "schedule":
        from src.scheduler import start_scheduler
        start_scheduler()
    else:
        from src.agent import run_agent
        asyncio.run(run_agent())


if __name__ == "__main__":
    main()
