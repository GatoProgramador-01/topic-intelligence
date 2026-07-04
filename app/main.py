from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db.mongo import close_client, ensure_indexes
from app.routers import topics


@asynccontextmanager
async def lifespan(app: FastAPI):
    await ensure_indexes()
    yield
    await close_client()


app = FastAPI(
    title="Topic Intelligence",
    description="Trending topic discovery and prompt generation for content pipelines.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(topics.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
