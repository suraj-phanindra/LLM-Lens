# LLMLens — AI Brand Intelligence Platform

## Architecture
- Monorepo: `backend/` (Python/FastAPI/Poetry) + `frontend/` (Next.js/TypeScript/bun)
- PostgreSQL + Redis via docker-compose

## Backend Commands
- Activate venv: `.\.venv\Scripts\Activate.ps1` (from backend/)
- Run server: `poetry run uvicorn llmlens.main:app --reload`
- Run tests: `poetry run pytest`
- Migrations: `poetry run alembic upgrade head`
- New migration: `poetry run alembic revision --autogenerate -m "description"`

## Frontend Commands
- Install: `bun install` (from frontend/)
- Dev server: `bun dev`
- Build: `bun run build`
- Lint: `bun run lint`

## Key Patterns
- All backend code is async/await
- Every LLM metric is probabilistic (confidence intervals, not point values)
- Raw LLM responses are stored permanently (data moat)
- LLM-as-analyst: cheap models parse outputs of monitored models
- Comparison-first design: brand_mentions has dedicated comparison fields
- No auth for MVP — single-user, single workspace

## Database
- PostgreSQL 16, async via asyncpg + SQLAlchemy 2.0
- Alembic for migrations
- Key tables: brands, query_templates, llm_responses, brand_mentions, visibility_snapshots

## File Structure Conventions
- Backend: `llmlens/{module}/` — core, models, schemas, api, llm, analysis, jobs, services
- Frontend: `src/app/` for pages, `src/components/` for UI, `src/lib/` for utilities
- Tests mirror source structure: `tests/{module}/`
