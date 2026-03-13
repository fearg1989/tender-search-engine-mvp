"""
Tests unitarios para los casos de uso GetLeads y ExtractFeed.

Utilizan mocks para aislar la lógica de negocio de la infraestructura.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from app.application.use_cases.extract_feed import ExtractFeed
from app.application.use_cases.get_leads import GetLeads
from app.domain.entities.licitacion import EstadoLicitacion, Licitacion


# ── Fixtures ──────────────────────────────────────────────────────────


@pytest.fixture
def sample_leads() -> list[Licitacion]:
    """Genera una lista de licitaciones de ejemplo."""
    return [
        Licitacion(
            id=1,
            titulo="Desarrollo de software para gestión municipal",
            organismo="Ayuntamiento de Madrid",
            presupuesto=150_000.0,
            fecha_publicacion=datetime(2026, 1, 15),
            url="https://example.com/licitacion/1",
            estado=EstadoLicitacion.PENDIENTE,
            etiquetas=["software"],
        ),
        Licitacion(
            id=2,
            titulo="Migración a la nube AWS de sistemas",
            organismo="Ministerio de Hacienda",
            presupuesto=500_000.0,
            fecha_publicacion=datetime(2026, 2, 10),
            url="https://example.com/licitacion/2",
            estado=EstadoLicitacion.PENDIENTE,
            etiquetas=["migración", "nube", "aws"],
        ),
        Licitacion(
            id=3,
            titulo="Suministro de mobiliario de oficina",
            organismo="Diputación de Sevilla",
            presupuesto=30_000.0,
            fecha_publicacion=datetime(2026, 3, 1),
            url="https://example.com/licitacion/3",
            estado=EstadoLicitacion.RECHAZADO,
            etiquetas=[],
        ),
    ]


@pytest.fixture
def mock_repository() -> MagicMock:
    return MagicMock()


@pytest.fixture
def mock_feed_service() -> MagicMock:
    return MagicMock()


# ── GetLeads Tests ────────────────────────────────────────────────────


class TestGetLeads:
    """Tests para el caso de uso GetLeads."""

    def test_execute_returns_all_leads(
        self, mock_repository: MagicMock, sample_leads: list[Licitacion]
    ) -> None:
        """Debe devolver todas las licitaciones cuando no se filtra."""
        mock_repository.get_all.return_value = sample_leads

        use_case = GetLeads(repository=mock_repository)
        result = use_case.execute()

        assert len(result) == 3
        mock_repository.get_all.assert_called_once_with(estado=None)

    def test_execute_filters_by_estado(
        self, mock_repository: MagicMock, sample_leads: list[Licitacion]
    ) -> None:
        """Debe filtrar licitaciones por estado cuando se especifica."""
        pendientes = [l for l in sample_leads if l.estado == EstadoLicitacion.PENDIENTE]
        mock_repository.get_all.return_value = pendientes

        use_case = GetLeads(repository=mock_repository)
        result = use_case.execute(estado=EstadoLicitacion.PENDIENTE)

        assert len(result) == 2
        assert all(l.estado == EstadoLicitacion.PENDIENTE for l in result)
        mock_repository.get_all.assert_called_once_with(estado=EstadoLicitacion.PENDIENTE)

    def test_execute_returns_empty_list(self, mock_repository: MagicMock) -> None:
        """Debe devolver lista vacía cuando no hay licitaciones."""
        mock_repository.get_all.return_value = []

        use_case = GetLeads(repository=mock_repository)
        result = use_case.execute()

        assert result == []


# ── ExtractFeed Tests ─────────────────────────────────────────────────


class TestExtractFeed:
    """Tests para el caso de uso ExtractFeed."""

    def test_execute_filters_and_saves_new_leads(
        self,
        mock_repository: MagicMock,
        mock_feed_service: MagicMock,
    ) -> None:
        """Debe filtrar por keywords, deduplicar y guardar nuevas licitaciones."""
        raw_entries = [
            Licitacion(
                titulo="Plataforma de datos en la nube",
                organismo="AEAT",
                url="https://example.com/1",
            ),
            Licitacion(
                titulo="Compra de sillas de oficina",
                organismo="Ministerio X",
                url="https://example.com/2",
            ),
        ]
        mock_feed_service.fetch_entries.return_value = raw_entries
        mock_repository.exists_by_url.return_value = False
        mock_repository.save_many.return_value = [raw_entries[0]]

        use_case = ExtractFeed(
            feed_service=mock_feed_service,
            repository=mock_repository,
        )
        result = use_case.execute()

        assert len(result) == 1
        assert "datos" in result[0].etiquetas or "nube" in result[0].etiquetas
        mock_repository.save_many.assert_called_once()

    def test_execute_skips_duplicates(
        self,
        mock_repository: MagicMock,
        mock_feed_service: MagicMock,
    ) -> None:
        """No debe guardar licitaciones que ya existen por URL."""
        raw_entries = [
            Licitacion(
                titulo="Software de gestión documental",
                organismo="Gobierno Vasco",
                url="https://example.com/existing",
            ),
        ]
        mock_feed_service.fetch_entries.return_value = raw_entries
        mock_repository.exists_by_url.return_value = True

        use_case = ExtractFeed(
            feed_service=mock_feed_service,
            repository=mock_repository,
        )
        result = use_case.execute()

        assert result == []
        mock_repository.save_many.assert_not_called()

    def test_execute_handles_empty_feed(
        self,
        mock_repository: MagicMock,
        mock_feed_service: MagicMock,
    ) -> None:
        """Debe manejar un feed vacío sin errores."""
        mock_feed_service.fetch_entries.return_value = []

        use_case = ExtractFeed(
            feed_service=mock_feed_service,
            repository=mock_repository,
        )
        result = use_case.execute()

        assert result == []
