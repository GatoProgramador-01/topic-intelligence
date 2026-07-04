from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "topic_intelligence"

    tavily_api_key: str = ""
    tavily_enrich_top_n: int = 5

    fetch_cron: str = "0 */6 * * *"

    weight_trend_velocity: float = 0.35
    weight_niche_value: float = 0.35
    weight_source_diversity: float = 0.20
    weight_tavily_score: float = 0.10

    reddit_user_agent: str = "topic-intelligence/0.1.0"
    admin_api_key: str = ""

    # Niche value scores (0-10) — higher = more Medium earning potential
    niche_values: dict[str, float] = {
        "self_improvement": 9.0,
        "productivity": 8.5,
        "finance": 8.5,
        "mental_health": 8.0,
        "relationships": 7.5,
        "parenting": 7.5,
        "spirituality": 6.5,
        "ai_ml": 7.0,
        "programming": 6.0,
        "startups": 7.0,
        "travel": 5.5,
        "general": 5.0,
    }


settings = Settings()
