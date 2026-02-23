"""FastAPI application factory."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from llmlens.core.config import get_settings
from llmlens.core.logger import setup_logging, logger
from llmlens.api import health, brands, queries, analysis


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    await logger.ainfo("LLMLens starting up", env=get_settings().app_env)
    yield
    await logger.ainfo("LLMLens shutting down")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        description="AI Brand Intelligence Platform",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register routers
    app.include_router(health.router)
    app.include_router(brands.router, prefix="/api")
    app.include_router(queries.router, prefix="/api")
    app.include_router(analysis.router, prefix="/api")

    return app


app = create_app()
