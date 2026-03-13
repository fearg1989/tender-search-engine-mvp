"""
Módulo de base de datos SQLite.

Gestiona la conexión y la inicialización del esquema.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Generator, Optional

from app.config import settings


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Crea una conexión a la base de datos SQLite."""
    path = db_path or settings.DATABASE_URL
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@contextmanager
def get_db(db_path: Optional[str] = None) -> Generator[sqlite3.Connection, None, None]:
    """Context manager que gestiona la conexión a la BD."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Optional[str] = None) -> None:
    """Crea las tablas necesarias si no existen."""
    with get_db(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS licitaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                organismo TEXT DEFAULT 'Desconocido',
                presupuesto REAL,
                fecha_publicacion TEXT NOT NULL,
                url TEXT DEFAULT '',
                estado TEXT NOT NULL DEFAULT 'PENDIENTE',
                etiquetas TEXT DEFAULT '[]'
            );
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_licitaciones_estado
            ON licitaciones (estado);
            """
        )
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_licitaciones_url
            ON licitaciones (url) WHERE url != '';
            """
        )
