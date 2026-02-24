"""Uses OpenAI to summarize news articles and generate actionable recommendations."""

import json
import logging

from openai import AsyncOpenAI

from src.config import OPENAI_API_KEY, OPENAI_MODEL
from src.news_fetcher import Article

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are an expert analyst specializing in AI and Web3 technologies. Your role is to:

1. Synthesize news articles into a clear, concise daily briefing.
2. Identify the most important trends and developments.
3. Provide actionable recommendations for professionals, investors, and builders \
in the AI and Web3 space.

Your output must be well-structured, insightful, and practical."""

USER_PROMPT_TEMPLATE = """\
Below are the latest news articles from the past 24 hours covering AI and Web3. \
Please produce a structured daily briefing with the following sections:

## Today's Top Stories
A brief overview of the 5-8 most significant stories, each with a one-sentence summary.

## AI Sector Summary
A 2-3 paragraph synthesis of key AI developments, trends, and their implications.

## Web3 Sector Summary
A 2-3 paragraph synthesis of key Web3/blockchain/crypto developments, trends, \
and their implications.

## Intersection: AI × Web3
Notable developments at the intersection of AI and Web3 (if any).

## Actionable Recommendations
Provide 5-7 specific, actionable recommendations based on the news. Each should:
- State the recommendation clearly
- Explain the reasoning (which news items support it)
- Indicate who it's most relevant to (investors, developers, founders, researchers, etc.)
- Suggest a concrete next step

## Key Metrics & Signals to Watch
List 3-5 specific metrics or signals to monitor based on today's developments.

---

### Articles:

{articles_text}
"""


def _format_articles(articles: list[Article]) -> str:
    """Format articles into a text block for the LLM prompt."""
    parts: list[str] = []
    for i, article in enumerate(articles, 1):
        parts.append(
            f"[{i}] {article.title}\n"
            f"    Source: {article.source} | Published: {article.published_at}\n"
            f"    URL: {article.url}\n"
            f"    {article.description}\n"
        )
    return "\n".join(parts)


async def generate_briefing(articles: list[Article]) -> str:
    """Generate the daily briefing using OpenAI."""
    if not OPENAI_API_KEY:
        raise ValueError(
            "OPENAI_API_KEY is required. Set it in your .env file or environment."
        )

    if not articles:
        return (
            "# Daily AI & Web3 Briefing\n\n"
            "No relevant articles were found in the past 24 hours. "
            "This may indicate an issue with the news sources or API keys."
        )

    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    articles_text = _format_articles(articles)
    user_prompt = USER_PROMPT_TEMPLATE.format(articles_text=articles_text)

    logger.info(
        "Sending %d articles to %s for summarization", len(articles), OPENAI_MODEL
    )

    response = await client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
        max_tokens=4000,
    )

    briefing = response.choices[0].message.content or ""
    logger.info("Briefing generated: %d characters", len(briefing))
    return briefing


async def generate_structured_recommendations(articles: list[Article]) -> list[dict]:
    """Generate structured recommendations as JSON for programmatic consumption."""
    if not OPENAI_API_KEY or not articles:
        return []

    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    articles_text = _format_articles(articles)

    response = await client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert AI and Web3 analyst. "
                    "Return ONLY valid JSON — no markdown fences, no commentary."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Based on these articles, produce a JSON array of actionable "
                    "recommendations. Each object must have keys: "
                    '"recommendation", "reasoning", "audience", "next_step", '
                    '"urgency" (high/medium/low), "category" (AI/Web3/AI×Web3).\n\n'
                    f"Articles:\n{articles_text}"
                ),
            },
        ],
        temperature=0.3,
        max_tokens=2000,
    )

    raw = response.choices[0].message.content or "[]"
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0]

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        logger.error("Failed to parse structured recommendations as JSON")
        return []
