"""
Configuración de la aplicación con pydantic-settings.

Carga variables de entorno desde .env o del sistema.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuración centralizada de la aplicación."""

    DATABASE_URL: str = "licitaciones.db"
    FEED_URL: str = (
        "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_643/"
        "licitacionesPerfilesContratanteCompleto3.atom"
    )
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    APP_TITLE: str = "Buscador de Licitaciones API"
    APP_VERSION: str = "1.0.0"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
