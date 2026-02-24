"""Tests for the news fetcher module."""

import asyncio

from src.news_fetcher import Article, _matches_topics, deduplicate


def test_matches_topics_ai():
    assert _matches_topics("OpenAI releases new GPT model") is True
    assert _matches_topics("Advances in machine learning") is True
    assert _matches_topics("Large language model breakthrough") is True


def test_matches_topics_web3():
    assert _matches_topics("Ethereum upgrade goes live") is True
    assert _matches_topics("New DeFi protocol launches") is True
    assert _matches_topics("Blockchain adoption grows") is True


def test_matches_topics_negative():
    assert _matches_topics("Sports scores from yesterday") is False
    assert _matches_topics("Weather forecast for tomorrow") is False


def test_deduplicate():
    articles = [
        Article("Breaking: AI News", "desc1", "url1", "Source1", "2025-01-01"),
        Article("Breaking: AI News", "desc2", "url2", "Source2", "2025-01-01"),
        Article("Different Story", "desc3", "url3", "Source3", "2025-01-01"),
    ]
    result = deduplicate(articles)
    assert len(result) == 2
    assert result[0].title == "Breaking: AI News"
    assert result[1].title == "Different Story"


def test_deduplicate_case_insensitive():
    articles = [
        Article("AI News Today", "d1", "u1", "S1", "2025-01-01"),
        Article("ai news today", "d2", "u2", "S2", "2025-01-01"),
    ]
    result = deduplicate(articles)
    assert len(result) == 1


def test_article_to_dict():
    article = Article("Title", "Desc", "http://example.com", "TestSource", "2025-01-01T00:00:00Z")
    d = article.to_dict()
    assert d["title"] == "Title"
    assert d["description"] == "Desc"
    assert d["url"] == "http://example.com"
    assert d["source"] == "TestSource"
    assert d["published_at"] == "2025-01-01T00:00:00Z"
