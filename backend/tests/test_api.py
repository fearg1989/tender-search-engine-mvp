"""
Tests de integración para los endpoints de la API.

Utiliza TestClient de FastAPI con SQLite en memoria.
"""

import pytest
from fastapi.testclient import TestClient

from app.application.use_cases.clear_leads import ClearLeads
from app.application.use_cases.extract_feed import ExtractFeed
from app.application.use_cases.get_leads import GetLeads
from app.application.use_cases.update_status import UpdateLeadStatus
from app.domain.entities.licitacion import EstadoLicitacion, Licitacion
from app.infrastructure.adapters.sqlite_repository import SQLiteLicitacionRepository
from app.infrastructure.api.routes import configure_routes, router
from app.application.use_cases.clear_leads import ClearLeads
from app.infrastructure.database import init_db

from unittest.mock import MagicMock
from fastapi import FastAPI


@pytest.fixture
def test_app() -> FastAPI:
    """Crea una aplicación FastAPI de prueba con BD en memoria."""
    app = FastAPI()
    app.include_router(router)

    # Inicializar BD en memoria
    init_db(":memory:")
    repo = SQLiteLicitacionRepository(":memory:")

    # Re-inicializar la BD para este repo (conexiones separadas en :memory:)
    # Usamos un archivo temporal en su lugar
    import tempfile
    import os

    db_file = os.path.join(tempfile.gettempdir(), "test_licitaciones.db")
    init_db(db_file)
    repo = SQLiteLicitacionRepository(db_file)

    mock_feed_service = MagicMock()
    mock_feed_service.fetch_entries.return_value = [
        Licitacion(
            titulo="Desarrollo software para administración",
            organismo="Test Org",
            url="https://example.com/test-1",
        ),
    ]

    configure_routes(
        get_leads=GetLeads(repository=repo),
        extract_feed=ExtractFeed(feed_service=mock_feed_service, repository=repo),
        update_status=UpdateLeadStatus(repository=repo),
        clear_leads=ClearLeads(repository=repo),
    )

    yield app

    # Limpieza
    if os.path.exists(db_file):
        os.remove(db_file)


@pytest.fixture
def client(test_app: FastAPI) -> TestClient:
    return TestClient(test_app)


class TestLeadsAPI:
    """Tests de integración para los endpoints de leads."""

    def test_get_leads_empty(self, client: TestClient) -> None:
        """GET /api/leads devuelve lista vacía inicialmente."""
        response = client.get("/api/leads")
        assert response.status_code == 200
        assert response.json() == []

    def test_extract_and_list_leads(self, client: TestClient) -> None:
        """POST /api/leads/extract crea leads y GET los recupera."""
        # Extraer del feed
        extract_response = client.post("/api/leads/extract")
        assert extract_response.status_code == 201
        extracted = extract_response.json()
        assert len(extracted) >= 1

        # Listar todos
        list_response = client.get("/api/leads")
        assert list_response.status_code == 200
        leads = list_response.json()
        assert len(leads) >= 1

    def test_update_lead_status(self, client: TestClient) -> None:
        """PATCH /api/leads/{id}/status actualiza el estado."""
        # Primero crear un lead
        client.post("/api/leads/extract")

        # Obtener leads
        leads = client.get("/api/leads").json()
        assert len(leads) > 0
        lead_id = leads[0]["id"]

        # Actualizar estado
        response = client.patch(
            f"/api/leads/{lead_id}/status",
            json={"estado": "CONTACTADO"},
        )
        assert response.status_code == 200
        assert response.json()["estado"] == "CONTACTADO"

    def test_update_nonexistent_lead_returns_404(self, client: TestClient) -> None:
        """PATCH con ID inexistente devuelve 404."""
        response = client.patch(
            "/api/leads/99999/status",
            json={"estado": "RECHAZADO"},
        )
        assert response.status_code == 404

    def test_filter_leads_by_estado(self, client: TestClient) -> None:
        """GET /api/leads?estado=PENDIENTE filtra correctamente."""
        client.post("/api/leads/extract")

        response = client.get("/api/leads?estado=PENDIENTE")
        assert response.status_code == 200
        leads = response.json()
        assert all(l["estado"] == "PENDIENTE" for l in leads)
