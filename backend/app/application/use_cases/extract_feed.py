"""
Caso de uso: ExtractFeed.

Extrae licitaciones de un feed Atom, filtra por palabras clave tecnológicas
y persiste las nuevas oportunidades detectadas.
"""

import logging
import unicodedata
from typing import Protocol

from app.domain.entities.licitacion import Licitacion
from app.domain.ports.licitacion_repository import LicitacionRepository

logger = logging.getLogger(__name__)

KEYWORDS: list[str] = [
    "software", "nube", "aws", "datos", "migracion", "cloud", "digital",
    "tecnologia", "informatica", "sistemas", "desarrollo", "aplicaciones",
    "plataforma", "saas", "azure", "infraestructura", "servidor", "licencias",
    "soporte", "mantenimiento"
]

def normalize_text(text: str) -> str:
    """Convierte a minúsculas y elimina diacríticos/acentos."""
    if not text:
        return ""
    text = text.lower()
    return "".join(
        c for c in unicodedata.normalize("NFD", text)
        if unicodedata.category(c) != "Mn"
    )

class FeedService(Protocol):
    """Puerto para el servicio de extracción de feeds."""

    def fetch_entries(self) -> list[Licitacion]: ...


class ExtractFeed:
    """Caso de uso para extraer y filtrar licitaciones del feed público."""

    def __init__(
        self,
        feed_service: FeedService,
        repository: LicitacionRepository,
    ) -> None:
        self._feed_service = feed_service
        self._repository = repository

    def execute(self) -> list[Licitacion]:
        """
        Extrae entradas del feed, filtra por palabras clave,
        deduplica y persiste las nuevas.

        Returns:
            Lista de nuevas licitaciones guardadas.
        """
        raw_entries = self._feed_service.fetch_entries()
        total_descargadas = len(raw_entries)
        logger.info(f"📊 Entradas descargadas del feed: {total_descargadas}")

        filtered = self._filter_by_keywords(raw_entries)
        total_filtradas = len(filtered)
        logger.info(f"🔎 Entradas que pasaron el filtro (relevantes): {total_filtradas}")

        new_leads: list[Licitacion] = []
        descartadas_duplicadas = 0
        
        for entry in filtered:
            if not self._repository.exists_by_url(entry.url):
                new_leads.append(entry)
            else:
                descartadas_duplicadas += 1
                
        logger.info(f"♻️ Entradas descartadas por URL duplicada: {descartadas_duplicadas}")

        if new_leads:
            saved = self._repository.save_many(new_leads)
            logger.info(f"✅ Licitaciones nuevas guardadas con éxito: {len(saved)}")
            return saved

        logger.info("ℹ️ No se encontraron licitaciones nuevas tras el filtrado y deduplicación.")
        return []

    @staticmethod
    def _filter_by_keywords(entries: list[Licitacion]) -> list[Licitacion]:
        """Filtra licitaciones usando normalización extrema y búsqueda de subcadenas."""
        result: list[Licitacion] = []
        keywords_norm = [normalize_text(kw) for kw in KEYWORDS]
        
        for entry in entries:
            # Expandir área de búsqueda concatenando título y resumen
            texto_completo = f"{entry.titulo} {entry.descripcion}"
            texto_norm = normalize_text(texto_completo)
            
            # Buscar subcadenas
            matched_tags = []
            for kw, kw_norm in zip(KEYWORDS, keywords_norm):
                if kw_norm in texto_norm:
                    matched_tags.append(kw)
                    
            if matched_tags:
                entry.etiquetas = matched_tags
                result.append(entry)
                
        return result
