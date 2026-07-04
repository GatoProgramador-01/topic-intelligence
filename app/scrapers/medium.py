import httpx
from bs4 import BeautifulSoup
from app.models.topic import NicheCategory, SourceSignal, RawTopic

# Medium trending tags that map to broad niches
TRENDING_TAGS: dict[str, NicheCategory] = {
    "self-improvement": NicheCategory.self_improvement,
    "productivity": NicheCategory.productivity,
    "personal-finance": NicheCategory.finance,
    "mental-health": NicheCategory.mental_health,
    "relationships": NicheCategory.relationships,
    "parenting": NicheCategory.parenting,
    "spirituality": NicheCategory.spirituality,
    "artificial-intelligence": NicheCategory.ai_ml,
    "machine-learning": NicheCategory.ai_ml,
    "programming": NicheCategory.programming,
    "startup": NicheCategory.startups,
    "travel": NicheCategory.travel,
    "technology": NicheCategory.general,
    "writing": NicheCategory.self_improvement,
    "mindfulness": NicheCategory.spirituality,
    "entrepreneurship": NicheCategory.startups,
    "investing": NicheCategory.finance,
    "health": NicheCategory.mental_health,
    "life": NicheCategory.self_improvement,
    "psychology": NicheCategory.mental_health,
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


async def fetch(run_id: str) -> list[RawTopic]:
    topics: list[RawTopic] = []
    async with httpx.AsyncClient(timeout=15, headers=HEADERS, follow_redirects=True) as client:
        for tag, niche in list(TRENDING_TAGS.items())[:8]:
            try:
                url = f"https://medium.com/tag/{tag}"
                resp = await client.get(url)
                if resp.status_code != 200:
                    continue
                soup = BeautifulSoup(resp.text, "lxml")
                # Medium renders article titles in h2/h3 elements
                for el in soup.find_all(["h2", "h3"], limit=5):
                    title = el.get_text(strip=True)
                    if len(title) < 15:
                        continue
                    topics.append(RawTopic(
                        title=title,
                        niche=niche,
                        sources=[SourceSignal(
                            source=f"medium/tag/{tag}",
                            url=url,
                            score=0,
                            mentions=1,
                        )],
                        fetch_run_id=run_id,
                    ))
            except Exception:
                continue
    return topics
