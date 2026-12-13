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
