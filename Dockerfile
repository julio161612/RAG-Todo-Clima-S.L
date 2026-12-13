# ======================================================================================
# ETAPA 1: indexador. Construye el índice a partir de los PDF del repositorio.
# (Lleva Tesseract y el lector de PDF; esta etapa NO se despliega.)
# ======================================================================================
FROM python:3.12-slim AS indexador

# OCR en español para el PDF escaneado
RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-spa \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Primero las dependencias: cambian poco, y así Docker reutiliza esta capa en cada build
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después el código y los PDF, que cambian más
COPY comun/ comun/
COPY ingesta/ ingesta/
COPY data/ data/

# Crea chroma_db/ (índice vectorial + chunks.jsonl) y descarga el modelo de embeddings
RUN python -m ingesta.ingestar


# ======================================================================================
# ETAPA 2: imagen final (la que se despliega). Solo lo que necesita la API.
# Sin Tesseract, sin lector de PDF: de la etapa 1 solo se copian el índice y el modelo.
# ======================================================================================
FROM python:3.12-slim AS final

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

# Usuario sin privilegios: si alguien explotara la app, no sería root dentro del contenedor
RUN useradd --create-home --uid 1000 app

# 1. Dependencias exactas de la API (capa que casi nunca cambia)
COPY requirements-api.lock .
RUN pip install --no-cache-dir -r requirements-api.lock

# 2. Reranker (0,57 GB) horneado en la imagen. Solo necesita config.py para saber qué modelo y dónde.
COPY ingesta/__init__.py ingesta/config.py ingesta/
# La carpeta se crea YA con el propietario final y la descarga la hace ese usuario: cambiar el
# propietario después (chown -R) copiaría los 588 MB a una capa nueva y la imagen pesaría de más.
RUN mkdir modelos_cache && chown app:app modelos_cache
USER app
RUN python -c "from ingesta import config; \
from fastembed.rerank.cross_encoder import TextCrossEncoder; \
TextCrossEncoder(config.MODELO_RERANKER, cache_dir=str(config.DIR_MODELOS))"

# 3. Modelo de embeddings e índice, construidos en la etapa 1 (se fusionan con la carpeta del reranker)
COPY --from=indexador --chown=app:app /app/modelos_cache modelos_cache
COPY --from=indexador --chown=app:app /app/chroma_db chroma_db

# 4. El código de la API (lo que más cambia, al final)
COPY app/ app/
COPY comun/ comun/

# A partir de aquí, nada se descarga: si falta un modelo, falla al arrancar en vez de descargarlo
ENV HF_HUB_OFFLINE=1

# Cloud Run indica el puerto en la variable PORT. La clave ANTHROPIC_API_KEY se inyecta al ejecutar.
ENV PORT=8080
EXPOSE 8080
CMD ["sh", "-c", "uvicorn app.api:app --host 0.0.0.0 --port ${PORT}"]
