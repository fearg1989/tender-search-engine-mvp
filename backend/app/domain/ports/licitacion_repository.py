"""
Puerto del repositorio de licitaciones.

Define el contrato (interfaz) que cualquier adaptador de persistencia
debe implementar. Principio de Inversión de Dependencias (DIP).
"""

from abc import ABC, abstractmethod
from typing import Optional

from app.domain.entities.licitacion import EstadoLicitacion, Licitacion


class LicitacionRepository(ABC):
    """Interfaz del repositorio de licitaciones."""

    @abstractmethod
    def get_all(self, estado: Optional[EstadoLicitacion] = None) -> list[Licitacion]:
        """Obtiene todas las licitaciones, opcionalmente filtradas por estado."""
        ...

    @abstractmethod
    def get_by_id(self, licitacion_id: int) -> Optional[Licitacion]:
        """Obtiene una licitación por su ID."""
        ...

    @abstractmethod
    def save(self, licitacion: Licitacion) -> Licitacion:
        """Persiste una nueva licitación y devuelve la entidad con ID asignado."""
        ...

    @abstractmethod
    def save_many(self, licitaciones: list[Licitacion]) -> list[Licitacion]:
        """Persiste múltiples licitaciones en lote."""
        ...

    @abstractmethod
    def update_status(
        self, licitacion_id: int, estado: EstadoLicitacion
    ) -> Optional[Licitacion]:
        """Actualiza el estado de una licitación existente."""
        ...

    @abstractmethod
    def exists_by_url(self, url: str) -> bool:
        """Verifica si ya existe una licitación con la URL dada (deduplicación)."""
        ...
