# LLMLens — AI Brand Intelligence Platform

Monitor how LLMs perceive your brand across AI-generated answers. LLMLens runs queries against multiple LLM providers (OpenAI, Anthropic, Gemini, Perplexity), extracts brand mentions, detects head-to-head comparisons, and produces probabilistic visibility metrics with confidence intervals.

## Why LLMLens?

- **800M weekly ChatGPT users** and 58% of consumers replacing traditional search with AI tools
- Brands have zero visibility into how LLMs position them — especially in comparison contexts like "Which to Choose" sections
- Every metric is a **distribution with confidence intervals**, not a point value (30 runs per query by default, Wilson score intervals)
- **Comparison-first design**: dedicated extraction of winner/positioning/decision factors from head-to-head matchups
- **Data moat**: all raw LLM responses stored permanently, building a longitudinal dataset of brand perception

## Architecture

```
LLMLens/
├── backend/          Python 3.11+ / FastAPI / SQLAlchemy 2.0 / PostgreSQL / Redis
│   └── llmlens/
│       ├── core/         Config, database, redis, logging, exceptions
│       ├── models/       SQLAlchemy ORM (brands, queries, responses, mentions, snapshots)
│       ├── schemas/      Pydantic request/response models
│       ├── api/          REST endpoints (brands, queries, analysis, dashboard)
│       ├── llm/          4 provider clients + registry + prompt templates
│       ├── analysis/     Extractor, comparison, sentiment, aggregator, recommendations
│       ├── jobs/         Query runner (async semaphore), APScheduler
│       └── services/     Brand, dashboard, monitoring services
│
├── frontend/         Next.js 15 / TypeScript strict / shadcn/ui / Tailwind CSS
│   └── src/
│       ├── app/          6 pages (dashboard, comparisons, trends, explorer, recommendations, settings)
│       ├── components/   Layout, dashboard, comparisons, trends, explorer, recommendations, UI primitives
│       ├── lib/          API client, types, mock data, utilities
│       └── hooks/        useBrandVisibility, useComparisons, useTrends, useQueryExplorer
│
└── docker-compose.yml    PostgreSQL 16 + Redis 7
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+ / [Bun](https://bun.sh)
- [Poetry](https://python-poetry.org)
- Docker & Docker Compose

### 1. Infrastructure

```bash
docker-compose up -d
```

### 2. Backend

```bash
cd backend
poetry install
cp ../.env.example ../.env   # Add your API keys
poetry run alembic upgrade head
poetry run uvicorn llmlens.main:app --reload
```

API available at `http://localhost:8000` — docs at `/docs`.

### 3. Frontend

```bash
cd frontend
bun install
bun dev
```

App available at `http://localhost:3000`.

## Configuration

Copy `.env.example` to `.env` and set your API keys:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL async connection string |
| `REDIS_URL` | Redis connection string |
| `OPENAI_API_KEY` | OpenAI API key |
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `GOOGLE_API_KEY` | Google Gemini API key |
| `PERPLEXITY_API_KEY` | Perplexity API key |
| `DEFAULT_RUNS_PER_QUERY` | Runs per query for statistical significance (default: 30) |
| `MAX_CONCURRENT_LLM_CALLS` | Concurrency limit for LLM API calls (default: 10) |

## Key Features

### Dashboard
Visibility scores per LLM, Share of Voice chart, sentiment distribution, competitor snapshot — all with confidence intervals.

### Comparisons
Head-to-head win rate matrix, "Which to Choose" cards showing the winner with decision factors, positioning labels.

### Trends
Temporal visibility charts with CI bands, model drift detection across provider updates.

### Query Explorer
Test custom prompts against any combination of LLM providers with configurable run counts. See real-time execution progress and cost estimates.

### Recommendations
Rules-based engine that flags: low visibility, poor win rates, negative sentiment, provider-specific gaps, and unfavorable positioning labels. Each recommendation includes evidence and suggested actions.

## Analysis Pipeline

```
Query → N runs across M LLMs → Raw responses stored
    ↓
Brand Extraction (keyword match + LLM NER)
    ↓
Comparison Detection (winner, positioning, decision factors)
    ↓
Sentiment Classification (LLM-as-analyst)
    ↓
Statistical Aggregation (Wilson score CIs)
    ↓
Recommendations (rules-based engine)
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `GET/POST` | `/api/brands` | List/create brands |
| `GET/PATCH/DELETE` | `/api/brands/{id}` | Get/update/delete brand |
| `POST` | `/api/brands/groups` | Create competitive group |
| `GET` | `/api/queries/providers` | List LLM providers |
| `GET/POST` | `/api/queries/templates` | List/create query templates |
| `POST` | `/api/queries/execute` | Start query execution |
| `GET` | `/api/queries/executions/{id}` | Check execution status |
| `GET` | `/api/dashboard` | Dashboard data |
| `POST` | `/api/analysis/run` | Trigger analysis pipeline |
| `GET` | `/api/analysis/visibility/{brand_id}` | Visibility snapshots |
| `GET` | `/api/analysis/trends/{brand_id}` | Trend data |
| `GET` | `/api/recommendations` | List recommendations |

## Testing

```bash
cd backend
poetry run pytest
```

## License

Proprietary — CompanyInsights.AI
