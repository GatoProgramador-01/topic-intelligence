from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field
from bson import ObjectId


class NicheCategory(str, Enum):
    self_improvement = "self_improvement"
    productivity = "productivity"
    finance = "finance"
    mental_health = "mental_health"
    relationships = "relationships"
    parenting = "parenting"
    spirituality = "spirituality"
    ai_ml = "ai_ml"
    programming = "programming"
    startups = "startups"
    travel = "travel"
    general = "general"


class SourceSignal(BaseModel):
    source: str
    url: str
    score: int = 0
    mentions: int = 1


class TavilyEnrichment(BaseModel):
    summary: str
    key_facts: list[str]
    suggested_angle: str
    target_audience: str
    tavily_score: float


class ScoreBreakdown(BaseModel):
    trend_velocity: float
    niche_value: float
    source_diversity: float
    tavily_score: float
    composite: float


class RawTopic(BaseModel):
    title: str
    niche: NicheCategory
    sources: list[SourceSignal]
    fetch_run_id: str
    fetched_at: datetime = Field(default_factory=datetime.utcnow)


class ScoredTopic(BaseModel):
    id: str | None = None
    title: str
    niche: NicheCategory
    sources: list[SourceSignal]
    score: ScoreBreakdown
    enrichment: TavilyEnrichment | None = None
    prompt: str | None = None
    used: bool = False
    fetch_run_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TopicFeedback(BaseModel):
    topic_id: str
    used: bool = True
    result_quality: int | None = Field(None, ge=1, le=10)
    notes: str = ""
    recorded_at: datetime = Field(default_factory=datetime.utcnow)


class FetchRun(BaseModel):
    id: str | None = None
    status: str = "running"
    topics_found: int = 0
    topics_enriched: int = 0
    started_at: datetime = Field(default_factory=datetime.utcnow)
    finished_at: datetime | None = None
    error: str | None = None
