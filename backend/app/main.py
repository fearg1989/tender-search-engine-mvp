"""
Punto de entrada de la aplicación FastAPI.

Configura CORS, inyección de dependencias, eventos de ciclo de vida
y monta las rutas de la API.
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.application.use_cases.clear_leads import ClearLeads
from app.application.use_cases.extract_feed import ExtractFeed
from app.application.use_cases.get_leads import GetLeads
from app.application.use_cases.update_status import UpdateLeadStatus
from app.config import settings
from app.infrastructure.adapters.feed_service import AtomFeedService
from app.infrastructure.adapters.sqlite_repository import SQLiteLicitacionRepository
from app.infrastructure.api.routes import configure_routes, router
from app.infrastructure.database import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Evento de ciclo de vida: inicializa la BD al arrancar."""
    logger.info("Inicializando base de datos en %s", settings.DATABASE_URL)
    init_db()

    # ── Dependency Injection (Composición en la raíz) ─────────────
    repository = SQLiteLicitacionRepository()
    feed_service = AtomFeedService(feed_url=settings.FEED_URL)

    get_leads_uc = GetLeads(repository=repository)
    extract_feed_uc = ExtractFeed(feed_service=feed_service, repository=repository)
    update_status_uc = UpdateLeadStatus(repository=repository)
    clear_leads_uc = ClearLeads(repository=repository)

    configure_routes(
        get_leads=get_leads_uc,
        extract_feed=extract_feed_uc,
        update_status=update_status_uc,
        clear_leads=clear_leads_uc,
    )

    logger.info("🚀 %s v%s lista para recibir peticiones.", settings.APP_TITLE, settings.APP_VERSION)
    yield
    logger.info("Apagando aplicación.")


def create_app() -> FastAPI:
    """Factory de la aplicación FastAPI."""
    app = FastAPI(
        title=settings.APP_TITLE,
        version=settings.APP_VERSION,
        description="API para identificar oportunidades tecnológicas en licitaciones públicas españolas.",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Rutas ─────────────────────────────────────────────────────
    app.include_router(router)

    return app


app = create_app()
