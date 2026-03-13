"""
Entidades del dominio — Licitación (Lead de contratación pública).

Capa de Dominio: modelos puros sin dependencias externas.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class EstadoLicitacion(str, Enum):
    """Estados posibles de una licitación en el pipeline comercial."""

    PENDIENTE = "PENDIENTE"
    CONTACTADO = "CONTACTADO"
    RECHAZADO = "RECHAZADO"
    CERRADO = "CERRADO"


class Licitacion(BaseModel):
    """Modelo de dominio que representa una licitación pública."""

    id: Optional[int] = None
    titulo: str = Field(..., min_length=1, max_length=500)
    descripcion: str = Field(default="")
    organismo: str = Field(default="Desconocido", max_length=300)
    presupuesto: Optional[float] = None
    fecha_publicacion: datetime = Field(default_factory=datetime.utcnow)
    url: str = Field(default="")
    estado: EstadoLicitacion = Field(default=EstadoLicitacion.PENDIENTE)
    etiquetas: list[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class UpdateStatusRequest(BaseModel):
    """DTO para actualizar el estado de una licitación."""

    estado: EstadoLicitacion
