# AI & Web3 Daily News Agent

An automated agent that runs daily at 8:00 AM PST to compile a concise summary of the most recent AI and Web3 news from the past 24 hours, along with actionable recommendations.

## Features

- **Multi-source news aggregation** — Pulls articles from NewsAPI and curated RSS feeds (CoinDesk, The Block, MIT AI News, VentureBeat, Decrypt, TechCrunch)
- **Intelligent filtering** — Filters articles by relevance to AI and Web3 topics, deduplicates results
- **LLM-powered summarization** — Uses OpenAI GPT to synthesize articles into a structured daily briefing
- **Actionable recommendations** — Generates specific recommendations with reasoning, target audience, urgency, and concrete next steps
- **Dual output** — Produces both a human-readable Markdown report and a machine-readable JSON file
- **Flexible scheduling** — Run on-demand or as a persistent scheduled service (daily at 8 AM PST)
- **Docker-ready** — Includes a Dockerfile for containerized deployment

## Quick Start

### Prerequisites

- Python 3.11+
- An [OpenAI API key](https://platform.openai.com/api-keys)
- (Optional) A [NewsAPI key](https://newsapi.org/register) for broader coverage

### Installation

```bash
# Clone and enter the repository
git clone <repo-url>
cd newsletter

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Copy the example environment file and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:

```
OPENAI_API_KEY=sk-your-key-here
NEWS_API_KEY=your-newsapi-key-here
```

### Usage

**Run once immediately:**

```bash
python main.py run
```

**Start the daily scheduler (8 AM PST):**

```bash
python main.py schedule
```

**Using Docker:**

```bash
docker build -t ai-web3-agent .

# Run once
docker run --env-file .env ai-web3-agent run

# Run scheduled
docker run -d --env-file .env ai-web3-agent schedule
```

## Output

Reports are written to the `output/` directory:

| File | Description |
|------|-------------|
| `briefing_YYYY-MM-DD.md` | Human-readable Markdown briefing |
| `briefing_YYYY-MM-DD.json` | Machine-readable JSON with articles, recommendations |

### Briefing Structure

1. **Today's Top Stories** — 5-8 most significant headlines
2. **AI Sector Summary** — Key developments and implications
3. **Web3 Sector Summary** — Key developments and implications
4. **AI × Web3 Intersection** — Cross-domain developments
5. **Actionable Recommendations** — Specific advice with reasoning and next steps
6. **Key Metrics & Signals to Watch** — Indicators to monitor

## Architecture

```
main.py               Entry point (CLI)
src/
  config.py            Configuration and environment variables
  news_fetcher.py      Multi-source news collection (NewsAPI + RSS)
  summarizer.py        OpenAI-based summarization and recommendation generation
  report_writer.py     Markdown and JSON report generation
  agent.py             Pipeline orchestration
  scheduler.py         APScheduler daily cron trigger (8 AM PST)
```

## Configuration Reference

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `OPENAI_API_KEY` | (required) | OpenAI API key |
| `NEWS_API_KEY` | (optional) | NewsAPI key for broader news coverage |
| `OPENAI_MODEL` | `gpt-4o` | OpenAI model to use |
| `OUTPUT_DIR` | `./output` | Directory for generated reports |
| `LOG_LEVEL` | `INFO` | Logging level |

## License

MIT
