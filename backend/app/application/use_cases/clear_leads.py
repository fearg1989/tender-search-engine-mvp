"""
Caso de uso para vaciar la base de datos de licitaciones.
"""

from app.domain.ports.licitacion_repository import LicitacionRepository


class ClearLeads:
    """Caso de uso para eliminar todas las licitaciones."""

    def __init__(self, repository: LicitacionRepository) -> None:
        self._repository = repository

    def execute(self) -> None:
        """Elimina todos los registros de licitaciones."""
        self._repository.clear_all()
