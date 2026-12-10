from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.middleware import SlowAPIMiddleware

from app.api.routes import (
    analytics,
    applications,
    auth,
    candidates,
    jobs,
    recommendations,
    saved_jobs,
    search,
)
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.rate_limit import limiter
from app.database.base import Base
from app.database.seed import seed_database
from app.database.session import SessionLocal, engine, init_db_extensions
import app.models  # noqa: F401

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting %s (%s)", settings.app_name, settings.app_env)
    init_db_extensions()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    description=(
        "Semantic Job Search Engine powered by SentenceTransformers (all-MiniLM-L6-v2), "
        "PostgreSQL + pgvector, and transparent hybrid ranking."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.state.limiter = limiter
register_exception_handlers(app)

app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

prefix = settings.api_v1_prefix
app.include_router(auth.router, prefix=prefix)
app.include_router(candidates.router, prefix=prefix)
app.include_router(jobs.router, prefix=prefix)
app.include_router(search.router, prefix=prefix)
app.include_router(recommendations.router, prefix=prefix)
app.include_router(saved_jobs.router, prefix=prefix)
app.include_router(applications.router, prefix=prefix)
app.include_router(analytics.router, prefix=prefix)


@app.get(f"{prefix}/health", tags=["Health"])
def health_check() -> dict:
    return {
        "status": "healthy",
        "service": settings.app_name,
        "embedding_model": settings.embedding_model_name,
        "database_dialect": "postgresql+pgvector" if settings.is_postgres else "sqlite",
    }


@app.get("/", tags=["Root"])
def root() -> dict:
    return {
        "name": settings.app_name,
        "docs": "/docs",
        "health": f"{prefix}/health",
    }
