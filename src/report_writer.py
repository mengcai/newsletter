"""Writes the daily briefing to disk and stdout."""

import json
import logging
from datetime import datetime
from pathlib import Path

from jinja2 import Template

from src.config import OUTPUT_DIR

logger = logging.getLogger(__name__)

REPORT_TEMPLATE = Template("""\
# Daily AI & Web3 Briefing — {{ date }}

{{ briefing }}

---

{% if recommendations %}
## Structured Recommendations (Machine-Readable)

{% for rec in recommendations %}
### {{ loop.index }}. {{ rec.recommendation }}
- **Category:** {{ rec.category | default("N/A") }}
- **Urgency:** {{ rec.urgency | default("N/A") }}
- **Audience:** {{ rec.audience | default("N/A") }}
- **Reasoning:** {{ rec.reasoning | default("N/A") }}
- **Next Step:** {{ rec.next_step | default("N/A") }}

{% endfor %}
{% endif %}

---
*Generated automatically by AI & Web3 News Agent*
*Report date: {{ date }}*
""")


def write_report(
    briefing: str,
    recommendations: list[dict],
    articles_data: list[dict],
) -> Path:
    """Write the Markdown report and JSON data to the output directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y-%m-%d")

    md_content = REPORT_TEMPLATE.render(
        date=today,
        briefing=briefing,
        recommendations=recommendations,
    )
    md_path = OUTPUT_DIR / f"briefing_{today}.md"
    md_path.write_text(md_content, encoding="utf-8")
    logger.info("Markdown report written to %s", md_path)

    json_path = OUTPUT_DIR / f"briefing_{today}.json"
    json_path.write_text(
        json.dumps(
            {
                "date": today,
                "articles": articles_data,
                "recommendations": recommendations,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    logger.info("JSON data written to %s", json_path)

    return md_path


def print_report(briefing: str) -> None:
    """Print the briefing to stdout."""
    separator = "=" * 72
    print(f"\n{separator}")
    print("  DAILY AI & WEB3 BRIEFING")
    print(f"{separator}\n")
    print(briefing)
    print(f"\n{separator}\n")
