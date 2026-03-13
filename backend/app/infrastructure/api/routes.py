"""
Rutas de la API REST (adaptador de entrada).

Endpoints que exponen los casos de uso a través de FastAPI.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.application.use_cases.clear_leads import ClearLeads
from app.application.use_cases.extract_feed import ExtractFeed
from app.application.use_cases.get_leads import GetLeads
from app.application.use_cases.update_status import LeadNotFoundError, UpdateLeadStatus
from app.domain.entities.licitacion import (
    EstadoLicitacion,
    Licitacion,
    UpdateStatusRequest,
)

router = APIRouter(prefix="/api", tags=["licitaciones"])


# ── Dependency Injection Holders ──────────────────────────────────────
# Se inyectan en main.py al arrancar la aplicación.

_get_leads_uc: GetLeads | None = None
_extract_feed_uc: ExtractFeed | None = None
_update_status_uc: UpdateLeadStatus | None = None
_clear_leads_uc: ClearLeads | None = None


def configure_routes(
    get_leads: GetLeads,
    extract_feed: ExtractFeed,
    update_status: UpdateLeadStatus,
    clear_leads: ClearLeads,
) -> None:
    """Configura las dependencias de los endpoints."""
    global _get_leads_uc, _extract_feed_uc, _update_status_uc, _clear_leads_uc
    _get_leads_uc = get_leads
    _extract_feed_uc = extract_feed
    _update_status_uc = update_status
    _clear_leads_uc = clear_leads


def _get_leads_dep() -> GetLeads:
    if _get_leads_uc is None:
        raise RuntimeError("GetLeads use case not configured")
    return _get_leads_uc


def _extract_feed_dep() -> ExtractFeed:
    if _extract_feed_uc is None:
        raise RuntimeError("ExtractFeed use case not configured")
    return _extract_feed_uc


def _update_status_dep() -> UpdateLeadStatus:
    if _update_status_uc is None:
        raise RuntimeError("UpdateLeadStatus use case not configured")
    return _update_status_uc


def _clear_leads_dep() -> ClearLeads:
    if _clear_leads_uc is None:
        raise RuntimeError("ClearLeads use case not configured")
    return _clear_leads_uc


# ── Endpoints ─────────────────────────────────────────────────────────


@router.get(
    "/leads",
    response_model=list[Licitacion],
    summary="Obtiene todas las licitaciones",
)
async def list_leads(
    estado: Optional[EstadoLicitacion] = Query(None, description="Filtrar por estado"),
    use_case: GetLeads = Depends(_get_leads_dep),
) -> list[Licitacion]:
    """Lista todas las licitaciones, con filtro opcional por estado."""
    return use_case.execute(estado=estado)


@router.post(
    "/leads/extract",
    response_model=list[Licitacion],
    status_code=status.HTTP_201_CREATED,
    summary="Extrae licitaciones del feed público",
)
async def extract_leads(
    use_case: ExtractFeed = Depends(_extract_feed_dep),
) -> list[Licitacion]:
    """Ejecuta la extracción de licitaciones del feed Atom."""
    return use_case.execute()


@router.patch(
    "/leads/{lead_id}/status",
    response_model=Licitacion,
    summary="Actualiza el estado de una licitación",
)
async def update_lead_status(
    lead_id: int,
    body: UpdateStatusRequest,
    use_case: UpdateLeadStatus = Depends(_update_status_dep),
) -> Licitacion:
    """Actualiza el estado (pipeline) de una licitación."""
    try:
        return use_case.execute(lead_id, body.estado)
    except LeadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.delete(
    "/leads",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Vacía toda la base de datos de licitaciones",
)
async def clear_all_leads(
    use_case: ClearLeads = Depends(_clear_leads_dep),
) -> None:
    """Elimina todos los registros de la tabla de licitaciones (peligroso en prod)."""
    use_case.execute()
