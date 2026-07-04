import asyncio
import uuid
from datetime import datetime
from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from bson import ObjectId

from app.db.mongo import get_db
from app.models.topic import FetchRun, NicheCategory, ScoredTopic, TopicFeedback
from app.scrapers import hn, reddit, devto, medium
from app.scoring.scorer import score_topics, apply_tavily_score
from app.enrichment.tavily import enrich
from app.prompt_generator.generator import generate_prompt, build_pipeline_payload
from app.config import settings

router = APIRouter(prefix="/topics", tags=["topics"])


async def _run_fetch_pipeline(run_id: str) -> None:
    db = get_db()
    try:
        # Gather raw topics from all sources in parallel
        results = await asyncio.gather(
            hn.fetch(run_id),
            reddit.fetch(run_id),
            devto.fetch(run_id),
            medium.fetch(run_id),
            return_exceptions=True,
        )
        raw = []
        for r in results:
            if isinstance(r, list):
                raw.extend(r)

        # Score all topics
        scored = score_topics(raw)

        # Enrich top N with Tavily
        top_n = scored[: settings.tavily_enrich_top_n]
        if settings.tavily_api_key:
            enrichments = await asyncio.gather(
                *[enrich(t) for t in top_n], return_exceptions=True
            )
            for topic, enrichment in zip(top_n, enrichments):
                if isinstance(enrichment, Exception):
                    continue
                topic.enrichment = enrichment
                apply_tavily_score(topic, enrichment.tavily_score)
                topic.prompt = generate_prompt(topic)

        # Re-sort after Tavily scores applied
        scored.sort(key=lambda t: t.score.composite, reverse=True)

        # Persist to MongoDB
        docs = [t.model_dump(exclude={"id"}) for t in scored]
        if docs:
            await db.scored_topics.insert_many(docs)

        await db.fetch_runs.update_one(
            {"_id": ObjectId(run_id)},
            {"$set": {
                "status": "completed",
                "topics_found": len(raw),
                "topics_enriched": len([t for t in top_n if t.enrichment]),
                "finished_at": datetime.utcnow(),
            }},
        )
    except Exception as e:
        await db.fetch_runs.update_one(
            {"_id": ObjectId(run_id)},
            {"$set": {"status": "failed", "error": str(e), "finished_at": datetime.utcnow()}},
        )


@router.post("/fetch", status_code=202)
async def trigger_fetch(background_tasks: BackgroundTasks):
    """Trigger a new scraping + scoring run asynchronously."""
    db = get_db()
    run = FetchRun()
    result = await db.fetch_runs.insert_one(run.model_dump(exclude={"id"}))
    run_id = str(result.inserted_id)
    background_tasks.add_task(_run_fetch_pipeline, run_id)
    return {"run_id": run_id, "status": "started"}


@router.get("")
async def list_topics(
    niche: NicheCategory | None = None,
    score_min: float = Query(0.0, ge=0.0, le=10.0),
    used: bool | None = None,
    limit: int = Query(20, ge=1, le=100),
):
    """List scored topics with optional filters, sorted by composite score desc."""
    db = get_db()
    query: dict = {"score.composite": {"$gte": score_min}}
    if niche:
        query["niche"] = niche.value
    if used is not None:
        query["used"] = used

    cursor = db.scored_topics.find(query).sort("score.composite", -1).limit(limit)
    topics = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        topics.append(doc)
    return topics


@router.get("/{topic_id}")
async def get_topic(topic_id: str):
    db = get_db()
    try:
        doc = await db.scored_topics.find_one({"_id": ObjectId(topic_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid topic ID")
    if not doc:
        raise HTTPException(status_code=404, detail="Topic not found")
    doc["id"] = str(doc.pop("_id"))
    return doc


@router.get("/{topic_id}/prompt")
async def get_prompt(topic_id: str):
    """Return the ready-to-use prompt and medium-agent-factory payload for a topic."""
    db = get_db()
    try:
        doc = await db.scored_topics.find_one({"_id": ObjectId(topic_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid topic ID")
    if not doc:
        raise HTTPException(status_code=404, detail="Topic not found")

    doc["id"] = str(doc.pop("_id"))
    topic = ScoredTopic(**doc)
    return {
        "prompt": topic.prompt or generate_prompt(topic),
        "pipeline_payload": build_pipeline_payload(topic),
    }


@router.post("/{topic_id}/feedback", status_code=200)
async def record_feedback(topic_id: str, feedback: TopicFeedback):
    """Mark a topic as used and optionally record result quality."""
    db = get_db()
    try:
        result = await db.scored_topics.update_one(
            {"_id": ObjectId(topic_id)},
            {"$set": {"used": feedback.used}},
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid topic ID")
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Topic not found")

    await db.topic_feedback.insert_one(feedback.model_dump())
    return {"ok": True}
