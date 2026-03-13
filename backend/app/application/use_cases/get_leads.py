"""
Caso de uso: GetLeads.

Obtiene las licitaciones del repositorio, opcionalmente filtradas por estado.
"""

from typing import Optional

from app.domain.entities.licitacion import EstadoLicitacion, Licitacion
from app.domain.ports.licitacion_repository import LicitacionRepository


class GetLeads:
    """Caso de uso para obtener leads de licitaciones."""

    def __init__(self, repository: LicitacionRepository) -> None:
        self._repository = repository

    def execute(
        self, estado: Optional[EstadoLicitacion] = None
    ) -> list[Licitacion]:
        """
        Ejecuta el caso de uso.

        Args:
            estado: Filtro opcional por estado de licitación.

        Returns:
            Lista de licitaciones que coinciden con los criterios.
        """
        return self._repository.get_all(estado=estado)
