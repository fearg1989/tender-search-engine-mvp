"""
Adaptador de persistencia SQLite para el repositorio de licitaciones.

Implementa el puerto LicitacionRepository utilizando consultas
parametrizadas para prevenir inyección SQL.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from typing import Optional

from app.domain.entities.licitacion import EstadoLicitacion, Licitacion
from app.domain.ports.licitacion_repository import LicitacionRepository
from app.infrastructure.database import get_db


class SQLiteLicitacionRepository(LicitacionRepository):
    """Implementación SQLite del repositorio de licitaciones."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self._db_path = db_path

    def _row_to_entity(self, row: sqlite3.Row) -> Licitacion:
        """Convierte una fila de SQLite en una entidad de dominio."""
        return Licitacion(
            id=row["id"],
            titulo=row["titulo"],
            organismo=row["organismo"],
            presupuesto=row["presupuesto"],
            fecha_publicacion=datetime.fromisoformat(row["fecha_publicacion"]),
            url=row["url"],
            estado=EstadoLicitacion(row["estado"]),
            etiquetas=json.loads(row["etiquetas"]) if row["etiquetas"] else [],
        )

    def get_all(self, estado: Optional[EstadoLicitacion] = None) -> list[Licitacion]:
        with get_db(self._db_path) as conn:
            if estado:
                cursor = conn.execute(
                    "SELECT * FROM licitaciones WHERE estado = ? ORDER BY fecha_publicacion DESC",
                    (estado.value,),
                )
            else:
                cursor = conn.execute(
                    "SELECT * FROM licitaciones ORDER BY fecha_publicacion DESC"
                )
            return [self._row_to_entity(row) for row in cursor.fetchall()]

    def get_by_id(self, licitacion_id: int) -> Optional[Licitacion]:
        with get_db(self._db_path) as conn:
            cursor = conn.execute(
                "SELECT * FROM licitaciones WHERE id = ?", (licitacion_id,)
            )
            row = cursor.fetchone()
            return self._row_to_entity(row) if row else None

    def save(self, licitacion: Licitacion) -> Licitacion:
        with get_db(self._db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO licitaciones (titulo, organismo, presupuesto, fecha_publicacion, url, estado, etiquetas)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    licitacion.titulo,
                    licitacion.organismo,
                    licitacion.presupuesto,
                    licitacion.fecha_publicacion.isoformat(),
                    licitacion.url,
                    licitacion.estado.value,
                    json.dumps(licitacion.etiquetas),
                ),
            )
            licitacion.id = cursor.lastrowid
            return licitacion

    def save_many(self, licitaciones: list[Licitacion]) -> list[Licitacion]:
        saved: list[Licitacion] = []
        with get_db(self._db_path) as conn:
            for lic in licitaciones:
                cursor = conn.execute(
                    """
                    INSERT INTO licitaciones (titulo, organismo, presupuesto, fecha_publicacion, url, estado, etiquetas)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        lic.titulo,
                        lic.organismo,
                        lic.presupuesto,
                        lic.fecha_publicacion.isoformat(),
                        lic.url,
                        lic.estado.value,
                        json.dumps(lic.etiquetas),
                    ),
                )
                lic.id = cursor.lastrowid
                saved.append(lic)
        return saved

    def update_status(
        self, licitacion_id: int, estado: EstadoLicitacion
    ) -> Optional[Licitacion]:
        with get_db(self._db_path) as conn:
            conn.execute(
                "UPDATE licitaciones SET estado = ? WHERE id = ?",
                (estado.value, licitacion_id),
            )
            cursor = conn.execute(
                "SELECT * FROM licitaciones WHERE id = ?", (licitacion_id,)
            )
            row = cursor.fetchone()
            return self._row_to_entity(row) if row else None

    def exists_by_url(self, url: str) -> bool:
        if not url:
            return False
        with get_db(self._db_path) as conn:
            cursor = conn.execute(
                "SELECT 1 FROM licitaciones WHERE url = ?", (url,)
            )
            return cursor.fetchone() is not None

    def clear_all(self) -> None:
        """Elimina todos los registros de la tabla licitaciones."""
        with get_db(self._db_path) as conn:
            conn.execute("DELETE FROM licitaciones")
