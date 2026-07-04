from collections import defaultdict
from app.config import settings
from app.models.topic import NicheCategory, RawTopic, ScoreBreakdown, ScoredTopic, SourceSignal


def _trend_velocity(sources: list[SourceSignal]) -> float:
    """Score 0-10 based on aggregate source scores and mention counts."""
    total = sum(s.score + s.mentions for s in sources)
    # Normalize: 1000+ aggregate points = 10
    return min(total / 100.0, 10.0)


def _source_diversity(sources: list[SourceSignal]) -> float:
    """Score 0-10: more distinct sources = higher score."""
    unique = len({s.source.split("/")[0] for s in sources})
    return min(unique * 2.5, 10.0)


def _niche_value(niche: NicheCategory) -> float:
    return settings.niche_values.get(niche.value, 5.0)


def _composite(breakdown: ScoreBreakdown) -> float:
    w = settings
    return round(
        breakdown.trend_velocity * w.weight_trend_velocity
        + breakdown.niche_value * w.weight_niche_value
        + breakdown.source_diversity * w.weight_source_diversity
        + breakdown.tavily_score * w.weight_tavily_score,
        4,
    )


def merge_raw_topics(raw: list[RawTopic]) -> list[RawTopic]:
    """Merge duplicate titles from multiple sources into single topics."""
    seen: dict[str, RawTopic] = {}
    for topic in raw:
        key = topic.title.lower().strip()
        if key in seen:
            seen[key].sources.extend(topic.sources)
        else:
            seen[key] = topic
    return list(seen.values())


def score_topics(raw: list[RawTopic]) -> list[ScoredTopic]:
    merged = merge_raw_topics(raw)
    scored: list[ScoredTopic] = []
    for topic in merged:
        velocity = _trend_velocity(topic.sources)
        diversity = _source_diversity(topic.sources)
        niche_val = _niche_value(topic.niche)
        breakdown = ScoreBreakdown(
            trend_velocity=round(velocity, 3),
            niche_value=round(niche_val, 3),
            source_diversity=round(diversity, 3),
            tavily_score=0.0,  # filled later by enrichment
            composite=0.0,
        )
        breakdown.composite = _composite(breakdown)
        scored.append(ScoredTopic(
            title=topic.title,
            niche=topic.niche,
            sources=topic.sources,
            score=breakdown,
            fetch_run_id=topic.fetch_run_id,
        ))
    return sorted(scored, key=lambda t: t.score.composite, reverse=True)


def apply_tavily_score(topic: ScoredTopic, tavily_score: float) -> ScoredTopic:
    topic.score.tavily_score = round(tavily_score, 3)
    topic.score.composite = _composite(topic.score)
    return topic
