import httpx
from app.models.topic import NicheCategory, SourceSignal, RawTopic

DEVTO_URL = "https://dev.to/api/articles?top=7&per_page=30"

_TAG_NICHE: dict[str, NicheCategory] = {
    "ai": NicheCategory.ai_ml,
    "machinelearning": NicheCategory.ai_ml,
    "python": NicheCategory.programming,
    "javascript": NicheCategory.programming,
    "typescript": NicheCategory.programming,
    "productivity": NicheCategory.productivity,
    "career": NicheCategory.self_improvement,
    "beginners": NicheCategory.programming,
    "webdev": NicheCategory.programming,
    "devops": NicheCategory.programming,
}


def _niche_from_tags(tags: list[str]) -> NicheCategory:
    for tag in tags:
        if tag.lower() in _TAG_NICHE:
            return _TAG_NICHE[tag.lower()]
    return NicheCategory.programming


async def fetch(run_id: str) -> list[RawTopic]:
    topics: list[RawTopic] = []
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(DEVTO_URL)
            resp.raise_for_status()
            for article in resp.json():
                title = article.get("title", "").strip()
                if not title:
                    continue
                tags = article.get("tag_list", [])
                topics.append(RawTopic(
                    title=title,
                    niche=_niche_from_tags(tags),
                    sources=[SourceSignal(
                        source="devto",
                        url=article.get("url", ""),
                        score=article.get("positive_reactions_count", 0),
                        mentions=article.get("comments_count", 0),
                    )],
                    fetch_run_id=run_id,
                ))
    except Exception:
        pass
    return topics
