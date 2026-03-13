"""
Servicio de extracción del feed Atom de contratación pública.

Adaptador de salida que implementa el protocolo FeedService utilizando
feedparser y requests para obtener licitaciones.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Optional

import feedparser
import requests

from app.domain.entities.licitacion import EstadoLicitacion, Licitacion

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT: int = 30


class AtomFeedService:
    """Servicio que extrae entradas de un feed Atom de contratación pública."""

    def __init__(self, feed_url: str) -> None:
        self._feed_url = feed_url

    def fetch_entries(self) -> list[Licitacion]:
        """
        Descarga y parsea el feed Atom, convirtiendo cada entrada
        en una entidad de dominio Licitacion.

        Returns:
            Lista de licitaciones extraídas del feed.
        """
        try:
            response = requests.get(
                self._feed_url,
                timeout=REQUEST_TIMEOUT,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Accept": "application/atom+xml,application/xml,text/xml,*/*",
                },
                verify=False,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Error al obtener el feed: %s", exc)
            return []

        feed = feedparser.parse(response.content)

        if feed.bozo:
            logger.warning("Feed con errores de parsing: %s", feed.bozo_exception)

        entries: list[Licitacion] = []
        for entry in feed.entries:
            licitacion = self._parse_entry(entry)
            if licitacion:
                entries.append(licitacion)

        logger.info("Extraídas %d entradas del feed.", len(entries))
        return entries

    @staticmethod
    def _parse_entry(entry: Any) -> Optional[Licitacion]:
        """Convierte una entrada del feed en una entidad Licitacion."""
        try:
            titulo = entry.get("title", "").strip()
            if not titulo:
                return None

            # Extraer organismo del campo summary o author
            organismo = (
                entry.get("author", "")
                or entry.get("summary", "")
                or "Desconocido"
            )
            if len(organismo) > 300:
                organismo = organismo[:297] + "..."

            # Parsear fecha de publicación
            fecha_str = entry.get("published", "") or entry.get("updated", "")
            try:
                fecha = datetime.fromisoformat(
                    fecha_str.replace("Z", "+00:00")
                ) if fecha_str else datetime.utcnow()
            except (ValueError, AttributeError):
                fecha = datetime.utcnow()

            url = entry.get("link", entry.get("id", ""))
            
            descripcion = entry.get("summary", "") or entry.get("description", "")

            return Licitacion(
                titulo=titulo,
                descripcion=descripcion,
                organismo=organismo,
                fecha_publicacion=fecha,
                url=url,
                estado=EstadoLicitacion.PENDIENTE,
                etiquetas=[],
            )
        except Exception as exc:
            logger.warning("Error parseando entrada del feed: %s", exc)
            return None
