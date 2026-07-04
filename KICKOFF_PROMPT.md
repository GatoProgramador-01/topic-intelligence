# Topic Intelligence — Sprint Kickoff Prompt

Pega esto en una nueva sesión de Claude Code para continuar el sprint de implementación.

---

## Contexto del proyecto

Estás trabajando en **`topic-intelligence`** — un microservicio FastAPI + MongoDB que detecta trending topics de múltiples fuentes (Hacker News, Reddit, DEV.to, Medium) y genera prompts listos para alimentar el pipeline `medium-agent-factory`.

**Repo:** `https://github.com/GatoProgramador-01/topic-intelligence`  
**Ruta local:** `C:\Users\lanitaEmperadora\Documents\github\topic-intelligence`  
**Stack:** Python 3.11 · FastAPI · Motor · httpx · BeautifulSoup4 · Tavily SDK

---

## Qué ya está construido (skeleton completo)

```
app/
├── main.py                    ✅ FastAPI app + lifespan
├── config.py                  ✅ Settings con Pydantic + niche_values configurables
├── models/topic.py            ✅ Pydantic models: RawTopic, ScoredTopic, FetchRun, etc.
├── db/mongo.py                ✅ Motor client + indexes
├── scrapers/
│   ├── hn.py                  ✅ Hacker News top stories
│   ├── reddit.py              ✅ 12 subreddits mapeados a nichos
│   ├── devto.py               ✅ DEV.to trending articles
│   └── medium.py              ✅ Medium tag pages (BS4)
├── scoring/scorer.py          ✅ Scoring compuesto (velocity + niche + diversity + tavily)
├── enrichment/tavily.py       ✅ Enriquecimiento Tavily top-N
├── prompt_generator/generator.py ✅ Genera prompt + pipeline_payload
└── routers/topics.py          ✅ Todos los endpoints REST
```

---

## Lo que falta completar este sprint

### Prioridad 1 — Tests
Escribir tests unitarios para:
- `scoring/scorer.py` — `score_topics()`, `merge_raw_topics()`, `apply_tavily_score()`
- `prompt_generator/generator.py` — `generate_prompt()`, `build_pipeline_payload()`
- `scrapers/*.py` — mock httpx responses, verificar parsing correcto
- `routers/topics.py` — integration tests con MongoDB in-memory o mongomock

Convención: `tests/test_<module>.py`, sin `__init__.py` en `tests/`, `pytest-asyncio` en modo `auto`.

### Prioridad 2 — CI/CD
Crear `.github/workflows/ci.yml`:
- Python 3.11, instalar dependencias, correr `pytest`
- No necesita MongoDB real en CI (usar mongomock o mocks)

### Prioridad 3 — README
`README.md` con:
- Quick start (`docker-compose up`)
- Variables de entorno (`.env.example` ya existe)
- Ejemplos de uso de cada endpoint con `curl`
- Descripción del scoring model y nichos

### Prioridad 4 — Scheduler (opcional este sprint)
En `app/main.py`, agregar APScheduler que ejecuta `_run_fetch_pipeline` según `FETCH_CRON` del `.env`.

---

## Endpoints disponibles (referencia rápida)

```bash
# Trigger scraping run
POST http://localhost:8001/topics/fetch

# Ver topics rankeados
GET http://localhost:8001/topics?score_min=5&limit=10

# Filtrar por nicho
GET http://localhost:8001/topics?niche=self_improvement

# Obtener prompt listo para medium-agent-factory
GET http://localhost:8001/topics/{id}/prompt

# Marcar topic como usado
POST http://localhost:8001/topics/{id}/feedback
{"topic_id": "{id}", "used": true, "result_quality": 8}
```

---

## Scoring model (para contexto)

```
composite = (trend_velocity  × 0.35)   # HN score + Reddit upvotes
          + (niche_value     × 0.35)   # Self-improvement=9, Finance=8.5, AI=7...
          + (source_diversity × 0.20)  # Cuántas fuentes distintas lo mencionan
          + (tavily_score    × 0.10)   # Solo top-5 por run
```

---

## Pipeline payload output (contrato con medium-agent-factory)

```json
GET /topics/{id}/prompt →
{
  "prompt": "Topic: ...\nNiche: ...\nContext: ...",
  "pipeline_payload": {
    "custom_topic": "string — va a custom_topic en /pipeline/run",
    "grounding_context": "string — va a grounding_context en /pipeline/run"
  }
}
```

---

## Instrucciones para empezar

```bash
cd C:\Users\lanitaEmperadora\Documents\github\topic-intelligence
cp .env.example .env
# Editar .env con TAVILY_API_KEY y MONGODB_URI

# Levantar con Docker
docker-compose up

# O correr en local
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8001
```

---

## Prioridad del sprint

1. Tests (Prioridad 1) — sin esto no hay CI
2. CI/CD (Prioridad 2)
3. README (Prioridad 3)
4. Scheduler (Prioridad 4, si hay tiempo)

Usa agentes paralelos donde sea posible. El repo ya tiene el skeleton completo — solo falta la capa de tests, CI y documentación.
