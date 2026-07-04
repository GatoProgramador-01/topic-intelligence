from tavily import TavilyClient
from app.config import settings
from app.models.topic import ScoredTopic, TavilyEnrichment


def _build_query(topic: ScoredTopic) -> str:
    return f"trending content ideas about: {topic.title} medium article 2025 2026"


def _score_from_results(results: list[dict]) -> float:
    """Derive a 0-10 score from Tavily result relevance scores."""
    if not results:
        return 0.0
    avg = sum(r.get("score", 0) for r in results) / len(results)
    return round(min(avg * 10, 10.0), 3)


def _extract_facts(results: list[dict]) -> list[str]:
    facts = []
    for r in results[:3]:
        content = r.get("content", "")
        if content:
            # Take first meaningful sentence as a fact
            sentence = content.split(".")[0].strip()
            if len(sentence) > 20:
                facts.append(sentence + ".")
    return facts


async def enrich(topic: ScoredTopic) -> TavilyEnrichment:
    client = TavilyClient(api_key=settings.tavily_api_key)
    query = _build_query(topic)

    response = client.search(
        query=query,
        search_depth="basic",
        max_results=5,
        include_answer=True,
    )

    results = response.get("results", [])
    answer = response.get("answer", "")
    tavily_score = _score_from_results(results)
    facts = _extract_facts(results)

    return TavilyEnrichment(
        summary=answer or topic.title,
        key_facts=facts,
        suggested_angle=f"A fresh perspective on {topic.title.lower()} for modern readers",
        target_audience=_infer_audience(topic.niche.value),
        tavily_score=tavily_score,
    )


def _infer_audience(niche: str) -> str:
    mapping = {
        "self_improvement": "ambitious professionals aged 25–45",
        "productivity": "knowledge workers and entrepreneurs",
        "finance": "people seeking financial independence",
        "mental_health": "adults navigating stress and burnout",
        "relationships": "people looking for meaningful connections",
        "parenting": "parents of young children",
        "spirituality": "readers on a personal growth journey",
        "ai_ml": "developers and tech professionals",
        "programming": "software engineers and developers",
        "startups": "founders and aspiring entrepreneurs",
        "travel": "experience-driven millennials and gen z",
        "general": "curious general readers on Medium",
    }
    return mapping.get(niche, "general Medium readers")
