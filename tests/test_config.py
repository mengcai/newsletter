"""Tests for configuration module."""

from src.config import (
    MAX_ARTICLES_TOTAL,
    NEWS_TOPICS,
    RSS_FEEDS,
    SCHEDULE_HOUR,
    SCHEDULE_MINUTE,
    SCHEDULE_TIMEZONE,
)


def test_schedule_defaults():
    assert SCHEDULE_HOUR == 8
    assert SCHEDULE_MINUTE == 0
    assert SCHEDULE_TIMEZONE == "US/Pacific"


def test_news_topics_not_empty():
    assert len(NEWS_TOPICS) > 0


def test_rss_feeds_not_empty():
    assert len(RSS_FEEDS) > 0
    for feed in RSS_FEEDS:
        assert "name" in feed
        assert "url" in feed


def test_max_articles_reasonable():
    assert MAX_ARTICLES_TOTAL > 0
    assert MAX_ARTICLES_TOTAL <= 100
