import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "./output"))
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

SCHEDULE_HOUR: int = 8
SCHEDULE_MINUTE: int = 0
SCHEDULE_TIMEZONE: str = "US/Pacific"

NEWS_TOPICS: list[str] = ["artificial intelligence", "web3", "blockchain AI", "crypto AI"]

NEWS_API_BASE_URL: str = "https://newsapi.org/v2/everything"

RSS_FEEDS: list[dict[str, str]] = [
    {"name": "CoinDesk", "url": "https://www.coindesk.com/arc/outboundfeeds/rss/"},
    {"name": "The Block", "url": "https://www.theblock.co/rss.xml"},
    {"name": "AI News (MIT)", "url": "https://news.mit.edu/topic/mitartificial-intelligence2-rss.xml"},
    {"name": "VentureBeat AI", "url": "https://venturebeat.com/category/ai/feed/"},
    {"name": "Decrypt", "url": "https://decrypt.co/feed"},
    {"name": "TechCrunch AI", "url": "https://techcrunch.com/category/artificial-intelligence/feed/"},
]

MAX_ARTICLES_PER_SOURCE: int = 20
MAX_ARTICLES_TOTAL: int = 50
