# Topic Intelligence — Design Spec
**Date:** 2026-07-03  
**Status:** Approved  
**Owner:** GatoProgramador-01

---

## Problem

The `medium-agent-factory` pipeline can generate high-quality articles but requires a human to supply topics manually. This creates a bottleneck and misses trending opportunities across all niches — not just tech.

---

## Solution

A standalone FastAPI microservice that:
1. Scrapes trending content signals from multiple free sources
2. Scores each topic by monetization potential on Medium (all niches)
3. Enriches top candidates with Tavily semantic search
4. Generates a ready-to-use prompt + `pipeline_payload` for medium-agent-factory

---

## Architecture

```
Sources                    Service                      Output
────────                   ────────                     ──────
HN API        ─┐
Reddit JSON   ─┤  scrapers/  →  scoring/  →  enrichment/  →  prompt_generator/
DEV.to API    ─┤
Medium tags   ─┘
                              MongoDB                   GET /topics/{id}/prompt
                              scored_topics             → pipeline_payload JSON
```

**Stack:** Python 3.11 · FastAPI · Motor (async MongoDB) · httpx · BeautifulSoup4 · Tavily SDK · Docker

---

## Scoring Model

```
composite = (trend_velocity  × 0.35)
          + (niche_value     × 0.35)
          + (source_diversity × 0.20)
          + (tavily_score    × 0.10)
```

### Niche Value Table (0–10)

| Niche | Score | Rationale |
|---|---|---|
| Self-improvement | 9.0 | Highest Medium earnings historically |
| Productivity | 8.5 | Perennial, wide audience |
| Finance | 8.5 | High-value readers |
| Mental health | 8.0 | Growing fast, high retention |
| Relationships | 7.5 | Emotional = high read time |
| Parenting | 7.5 | Loyal niche |
| Startups | 7.0 | Premium audience |
| AI/ML | 7.0 | Tech premium, competitive |
| Spirituality | 6.5 | Engaged niche |
| Programming | 6.0 | Tech audience, lower earnings/read |
| Travel | 5.5 | Seasonal, lower conversion |
| General | 5.0 | Fallback |

---

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/topics/fetch` | Trigger scraping + scoring run (async, 202) |
| GET | `/topics` | List topics (filters: niche, score_min, used, limit) |
| GET | `/topics/{id}` | Single topic detail |
| GET | `/topics/{id}/prompt` | Ready prompt + pipeline_payload |
| POST | `/topics/{id}/feedback` | Mark used, record quality score |
| GET | `/health` | Health check |

---

## MongoDB Collections

| Collection | Purpose |
|---|---|
| `scored_topics` | All processed topics with scores and prompts |
| `fetch_runs` | History of scraping runs with status + metrics |
| `topic_feedback` | User feedback per topic (for future ML ranking) |

---

## Prompt Output Contract

```
GET /topics/{id}/prompt → {
  "prompt": "Topic: ...\nNiche: ...\nContext: ...\nKey facts:\n- ...\nSuggested angle: ...\nTarget audience: ...",
  "pipeline_payload": {
    "custom_topic": "string",
    "grounding_context": "string"
  }
}
```

`pipeline_payload` is the exact JSON body for `POST /pipeline/run` in medium-agent-factory.

---

## Sources Detail

| Source | Endpoint | Auth | Niches covered |
|---|---|---|---|
| Hacker News | Firebase REST API | None | Tech, AI, startups |
| Reddit | Public JSON (`/hot.json`) | None (User-Agent only) | All niches via subreddit mapping |
| DEV.to | `/api/articles?top=7` | None | Tech/programming |
| Medium | Tag pages (BS4 scrape) | None | All niches via tag mapping |
| Tavily | Search API | `TAVILY_API_KEY` | Top 5 topics — semantic enrichment |

---

## Future Iterations

- **Feedback loop:** Track which topics produced high-earning articles, weight scoring accordingly
- **Google Trends integration:** pytrends for velocity signals
- **Scheduled auto-fetch:** APScheduler cron via env var `FETCH_CRON`
- **Topic deduplication across runs:** Title similarity with fuzzy matching
