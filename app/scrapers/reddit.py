import httpx
from app.config import settings
from app.models.topic import NicheCategory, SourceSignal, RawTopic

SUBREDDITS: dict[str, NicheCategory] = {
    "selfimprovement": NicheCategory.self_improvement,
    "productivity": NicheCategory.productivity,
    "personalfinance": NicheCategory.finance,
    "Parenting": NicheCategory.parenting,
    "spirituality": NicheCategory.spirituality,
    "mentalhealth": NicheCategory.mental_health,
    "relationship_advice": NicheCategory.relationships,
    "MachineLearning": NicheCategory.ai_ml,
    "artificial": NicheCategory.ai_ml,
    "technology": NicheCategory.general,
    "Entrepreneur": NicheCategory.startups,
    "travel": NicheCategory.travel,
}

HEADERS = {"User-Agent": settings.reddit_user_agent}


async def fetch(run_id: str) -> list[RawTopic]:
    topics: list[RawTopic] = []
    async with httpx.AsyncClient(timeout=10, headers=HEADERS) as client:
        for subreddit, niche in SUBREDDITS.items():
            try:
                url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit=15"
                resp = await client.get(url)
                if resp.status_code != 200:
                    continue
                posts = resp.json().get("data", {}).get("children", [])
                for post in posts:
                    data = post.get("data", {})
                    title = data.get("title", "").strip()
                    if not title or data.get("stickied"):
                        continue
                    topics.append(RawTopic(
                        title=title,
                        niche=niche,
                        sources=[SourceSignal(
                            source=f"reddit/r/{subreddit}",
                            url=f"https://reddit.com{data.get('permalink', '')}",
                            score=data.get("score", 0),
                            mentions=data.get("num_comments", 0),
                        )],
                        fetch_run_id=run_id,
                    ))
            except Exception:
                continue
    return topics
