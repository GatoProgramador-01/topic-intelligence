import asyncio
import httpx
from app.models.topic import NicheCategory, SourceSignal, RawTopic

HN_TOP_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"
FETCH_LIMIT = 60

_NICHE_KEYWORDS: dict[NicheCategory, list[str]] = {
    NicheCategory.ai_ml: ["llm", "gpt", "ai", "machine learning", "neural", "claude", "openai", "langchain", "agent"],
    NicheCategory.startups: ["startup", "founder", "yc", "vc", "funding", "saas", "product"],
    NicheCategory.programming: ["python", "rust", "typescript", "open source", "api", "library", "framework"],
    NicheCategory.finance: ["crypto", "bitcoin", "stock", "investing", "economy", "market"],
    NicheCategory.productivity: ["productivity", "workflow", "automation", "tool", "efficiency"],
}


def _classify_niche(title: str) -> NicheCategory:
    title_lower = title.lower()
    for niche, keywords in _NICHE_KEYWORDS.items():
        if any(kw in title_lower for kw in keywords):
            return niche
    return NicheCategory.general


async def fetch(run_id: str) -> list[RawTopic]:
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(HN_TOP_URL)
        resp.raise_for_status()
        story_ids = resp.json()[:FETCH_LIMIT]

        tasks = [client.get(HN_ITEM_URL.format(sid)) for sid in story_ids]
        responses = await asyncio.gather(*tasks, return_exceptions=True)

    topics: list[RawTopic] = []
    for r in responses:
        if isinstance(r, Exception):
            continue
        item = r.json()
        if item.get("type") != "story" or not item.get("title"):
            continue
        title = item["title"]
        topics.append(RawTopic(
            title=title,
            niche=_classify_niche(title),
            sources=[SourceSignal(
                source="hackernews",
                url=item.get("url", f"https://news.ycombinator.com/item?id={item['id']}"),
                score=item.get("score", 0),
                mentions=1,
            )],
            fetch_run_id=run_id,
        ))
    return topics
