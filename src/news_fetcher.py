"""Fetches recent AI and Web3 news from NewsAPI and RSS feeds."""

import logging
from datetime import datetime, timedelta, timezone

import feedparser
import httpx

from src.config import (
    MAX_ARTICLES_PER_SOURCE,
    MAX_ARTICLES_TOTAL,
    NEWS_API_BASE_URL,
    NEWS_API_KEY,
    NEWS_TOPICS,
    RSS_FEEDS,
)

logger = logging.getLogger(__name__)


class Article:
    def __init__(
        self,
        title: str,
        description: str,
        url: str,
        source: str,
        published_at: str,
    ):
        self.title = title
        self.description = description
        self.url = url
        self.source = source
        self.published_at = published_at

    def __repr__(self) -> str:
        return f"Article(title={self.title!r}, source={self.source!r})"

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "description": self.description,
            "url": self.url,
            "source": self.source,
            "published_at": self.published_at,
        }


async def fetch_from_newsapi(client: httpx.AsyncClient) -> list[Article]:
    """Fetch articles from NewsAPI for each configured topic."""
    if not NEWS_API_KEY:
        logger.warning("NEWS_API_KEY not set — skipping NewsAPI source")
        return []

    articles: list[Article] = []
    since = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

    for topic in NEWS_TOPICS:
        try:
            resp = await client.get(
                NEWS_API_BASE_URL,
                params={
                    "q": topic,
                    "from": since,
                    "sortBy": "publishedAt",
                    "language": "en",
                    "pageSize": MAX_ARTICLES_PER_SOURCE,
                    "apiKey": NEWS_API_KEY,
                },
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()

            for item in data.get("articles", []):
                articles.append(
                    Article(
                        title=item.get("title", ""),
                        description=item.get("description", "") or "",
                        url=item.get("url", ""),
                        source=item.get("source", {}).get("name", "Unknown"),
                        published_at=item.get("publishedAt", ""),
                    )
                )
        except Exception:
            logger.exception("Failed to fetch from NewsAPI for topic %r", topic)

    logger.info("Fetched %d articles from NewsAPI", len(articles))
    return articles


def _matches_topics(text: str) -> bool:
    """Check if text is relevant to AI or Web3."""
    keywords = [
        "ai", "artificial intelligence", "machine learning", "deep learning",
        "llm", "large language model", "gpt", "generative ai",
        "web3", "blockchain", "crypto", "defi", "nft", "decentralized",
        "token", "ethereum", "solana", "smart contract",
    ]
    lower = text.lower()
    return any(kw in lower for kw in keywords)


async def fetch_from_rss(client: httpx.AsyncClient) -> list[Article]:
    """Fetch articles from configured RSS feeds."""
    articles: list[Article] = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)

    for feed_info in RSS_FEEDS:
        try:
            resp = await client.get(feed_info["url"], timeout=15)
            resp.raise_for_status()
            feed = feedparser.parse(resp.text)

            count = 0
            for entry in feed.entries:
                if count >= MAX_ARTICLES_PER_SOURCE:
                    break

                published = entry.get("published_parsed") or entry.get("updated_parsed")
                if published:
                    pub_dt = datetime(*published[:6], tzinfo=timezone.utc)
                    if pub_dt < cutoff:
                        continue
                    pub_str = pub_dt.isoformat()
                else:
                    pub_str = ""

                title = entry.get("title", "")
                summary = entry.get("summary", "") or entry.get("description", "") or ""

                if not _matches_topics(f"{title} {summary}"):
                    continue

                articles.append(
                    Article(
                        title=title,
                        description=summary[:500],
                        url=entry.get("link", ""),
                        source=feed_info["name"],
                        published_at=pub_str,
                    )
                )
                count += 1

        except Exception:
            logger.exception("Failed to fetch RSS feed %r", feed_info["name"])

    logger.info("Fetched %d articles from RSS feeds", len(articles))
    return articles


def deduplicate(articles: list[Article]) -> list[Article]:
    """Remove duplicate articles based on title similarity."""
    seen_titles: set[str] = set()
    unique: list[Article] = []

    for article in articles:
        normalized = article.title.strip().lower()
        if normalized and normalized not in seen_titles:
            seen_titles.add(normalized)
            unique.append(article)

    return unique


async def fetch_all_news() -> list[Article]:
    """Fetch, deduplicate, and return recent AI/Web3 news articles."""
    async with httpx.AsyncClient() as client:
        newsapi_articles = await fetch_from_newsapi(client)
        rss_articles = await fetch_from_rss(client)

    combined = newsapi_articles + rss_articles
    unique = deduplicate(combined)

    unique.sort(key=lambda a: a.published_at, reverse=True)
    result = unique[:MAX_ARTICLES_TOTAL]

    logger.info(
        "Total articles after dedup and limit: %d (from %d raw)",
        len(result),
        len(combined),
    )
    return result
