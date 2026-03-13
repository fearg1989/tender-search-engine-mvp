FROM python:3.9-slim

WORKDIR /app

# Instalar dependencias del sistema necesarias
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copiar requerimientos e instalarlos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código fuente
COPY app app/

# Configurar variables de entorno predeterminadas para producción
ENV DATABASE_URL=/data/licitaciones.db
ENV CORS_ORIGINS='["*"]'
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

# Script de inicio
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
