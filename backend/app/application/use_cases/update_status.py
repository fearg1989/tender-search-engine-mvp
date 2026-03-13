"""
Caso de uso: UpdateLeadStatus.

Actualiza el estado de una licitación en el pipeline comercial.
"""

from app.domain.entities.licitacion import EstadoLicitacion, Licitacion
from app.domain.ports.licitacion_repository import LicitacionRepository


class LeadNotFoundError(Exception):
    """Se lanza cuando no se encuentra la licitación solicitada."""

    def __init__(self, licitacion_id: int) -> None:
        self.licitacion_id = licitacion_id
        super().__init__(f"Licitación con ID {licitacion_id} no encontrada.")


class UpdateLeadStatus:
    """Caso de uso para actualizar el estado de un lead."""

    def __init__(self, repository: LicitacionRepository) -> None:
        self._repository = repository

    def execute(self, licitacion_id: int, nuevo_estado: EstadoLicitacion) -> Licitacion:
        """
        Actualiza el estado de una licitación existente.

        Args:
            licitacion_id: ID de la licitación a actualizar.
            nuevo_estado: Nuevo estado a asignar.

        Returns:
            La licitación actualizada.

        Raises:
            LeadNotFoundError: Si la licitación no existe.
        """
        updated = self._repository.update_status(licitacion_id, nuevo_estado)
        if updated is None:
            raise LeadNotFoundError(licitacion_id)
        return updated
