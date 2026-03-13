"""
Tests unitarios para el caso de uso UpdateLeadStatus.
"""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from app.application.use_cases.update_status import LeadNotFoundError, UpdateLeadStatus
from app.domain.entities.licitacion import EstadoLicitacion, Licitacion


@pytest.fixture
def mock_repository() -> MagicMock:
    return MagicMock()


class TestUpdateLeadStatus:
    """Tests para el caso de uso UpdateLeadStatus."""

    def test_execute_updates_status_successfully(
        self, mock_repository: MagicMock
    ) -> None:
        """Debe actualizar el estado y devolver la entidad actualizada."""
        updated_lead = Licitacion(
            id=1,
            titulo="Desarrollo de software",
            organismo="Ayuntamiento de Madrid",
            fecha_publicacion=datetime(2026, 1, 15),
            estado=EstadoLicitacion.CONTACTADO,
        )
        mock_repository.update_status.return_value = updated_lead

        use_case = UpdateLeadStatus(repository=mock_repository)
        result = use_case.execute(1, EstadoLicitacion.CONTACTADO)

        assert result.estado == EstadoLicitacion.CONTACTADO
        mock_repository.update_status.assert_called_once_with(
            1, EstadoLicitacion.CONTACTADO
        )

    def test_execute_raises_when_not_found(
        self, mock_repository: MagicMock
    ) -> None:
        """Debe lanzar LeadNotFoundError si la licitación no existe."""
        mock_repository.update_status.return_value = None

        use_case = UpdateLeadStatus(repository=mock_repository)

        with pytest.raises(LeadNotFoundError) as exc_info:
            use_case.execute(999, EstadoLicitacion.RECHAZADO)

        assert exc_info.value.licitacion_id == 999
