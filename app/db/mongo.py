from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import settings

_client: AsyncIOMotorClient | None = None


def get_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(settings.mongodb_uri)
    return _client


def get_db() -> AsyncIOMotorDatabase:
    return get_client()[settings.mongodb_db]


async def close_client() -> None:
    global _client
    if _client:
        _client.close()
        _client = None


async def ensure_indexes() -> None:
    db = get_db()
    await db.scored_topics.create_index([("score.composite", -1)])
    await db.scored_topics.create_index([("niche", 1)])
    await db.scored_topics.create_index([("used", 1)])
    await db.scored_topics.create_index([("fetch_run_id", 1)])
    await db.fetch_runs.create_index([("started_at", -1)])
