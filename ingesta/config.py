"""Configuración de la ingesta: metadatos por documento y parámetros de chunking por tipo.

Decisión de diseño: los metadatos van en un manifiesto explícito (un diccionario) en lugar de
adivinarlos con expresiones regulares. Es más fiable y es lo que haría un equipo real: el
manifiesto vive en el repositorio y se revisa como cualquier otro cambio.
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_PDFS = RAIZ / "data" / "pdfs"
DIR_INDICE = RAIZ / "chroma_db"          # se puede cambiar con la variable INDEX_DIR
NOMBRE_COLECCION = "todoclima"
MODELO_EMBEDDINGS = "text-embedding-3-small"
MODELO_LLM = "claude-sonnet-5-5"          # modelo que redacta las respuestas

# Embeddings locales (fastembed): el modelo se descarga una vez en DIR_MODELOS.
MODELO_EMBEDDINGS_LOCAL = "jinaai/jina-embeddings-v2-base-es"
DIR_MODELOS = RAIZ / "modelos_cache"      # fuera de Git (ver .gitignore)

# Reranker (cross-encoder, multilingüe, versión int8: 0.57 GB). Misma carpeta de caché que los embeddings.
MODELO_RERANKER = "BAAI/bge-reranker-v2-m3-int8"

# Distancia máxima para considerar relevante un chunk (menor = más cercano).
# Medida con jina-embeddings-v2-base-es: preguntas con respuesta 0.66-0.85, fuera de tema > 1.68.
# La escala depende del modelo: si cambias de modelo, recalíbrala.
UMBRAL_DISTANCIA = 1.3
# Se mantiene como salida temprana barata: si ni el mejor vector llega, ni se carga el reranker.

# Puntuación mínima del reranker (BAAI/bge-reranker-v2-m3-int8) para que un fragmento llegue a Claude.
# Más puntuación = más relevante. Calibrado SOLO con las preguntas de desarrollo (5 candidatos):
#   - fragmento necesario con peor nota: -0.04 (E-12 sin modelo, manual AC-200)
#   - sin respuesta con mejor nota: -6.34 (permiso por matrimonio)
#   - rango seguro: de -6 a -1; se elige -4 sesgado a dejar pasar (un corte falso es más grave
#     que un paso falso, que el prompt cubre). Descarta 13 de 23 fragmentos de ruido.
# La escala depende del modelo: si cambias de reranker, recalíbrala.
UMBRAL_RERANKER = -4.0

# Límites de la demo pública (se pueden cambiar con variables de entorno, sin reconstruir la imagen).
# Contadores en memoria: se reinician si la instancia se reinicia. El techo de gasto duro es el
# límite mensual de la cuenta de Anthropic, no estos números.
LIMITE_PREGUNTAS_VISITANTE = int(os.getenv("LIMITE_PREGUNTAS_VISITANTE", "10"))   # por ventana
VENTANA_VISITANTE_S = int(os.getenv("VENTANA_VISITANTE_S", "3600"))               # 1 hora
LIMITE_LLAMADAS_DIA = int(os.getenv("LIMITE_LLAMADAS_DIA", "100"))                # a Claude, toda la demo

# Sube este número cada vez que cambies limpiar_texto o quitar_cabeceras_y_pies:
# fuerza a reindexar todo, porque los chunks guardados ya no serían los mismos.
VERSION_LIMPIEZA = 1

# --------------------------------------------------------------------------------------
# Chunking por tipo de documento.
# Los tamaños están en CARACTERES (aprox. 1 token ≈ 4 caracteres en español):
#   600 caracteres ≈ 150 tokens; 1200 ≈ 300 tokens; 2000 ≈ 500 tokens.
# El solapamiento (overlap) es el trozo repetido entre chunks contiguos para no cortar una idea.
# --------------------------------------------------------------------------------------
CHUNKING = {
    # Cada pregunta con su respuesta es una unidad completa: se corta justo antes de cada "¿"
    # y no hace falta solapamiento, porque mezclar dos preguntas confundiría la búsqueda.
    "faq": dict(chunk_size=600, chunk_overlap=0,
                separators=["\n¿", "\n", " ", ""], is_separator_regex=False),
    # Políticas: se corta por apartados numerados ("1. Objeto", "2. Días...").
    "politica": dict(chunk_size=900, chunk_overlap=120,
                     separators=[r"\n(?=\d+\. )", "\n", " ", ""], is_separator_regex=True),
    # Manuales: documentos largos con tablas y pasos. Chunks grandes y solapamiento ~13 %.
    "manual": dict(chunk_size=1500, chunk_overlap=200,
                   separators=[r"\n(?=\d+\. )", r"\n(?=\d+\.\d+ )", "\n", " ", ""],
                   is_separator_regex=True),
    # Contrato: se corta por cláusulas para no partir una cláusula por la mitad.
    "contrato": dict(chunk_size=1500, chunk_overlap=150,
                     separators=[r"\n(?=Cláusula \d+)", "\n", " ", ""], is_separator_regex=True),
    # Hoja escaneada: una sola página corta; un único chunk grande.
    "garantia": dict(chunk_size=2000, chunk_overlap=0,
                     separators=["\n\n", "\n", " ", ""], is_separator_regex=False),
}

# --------------------------------------------------------------------------------------
# Manifiesto de metadatos. "vigente" permite filtrar versiones antiguas en la consulta.
# "producto" permite filtrar por modelo: "general" = aplica a todos o a ninguno (siempre pasa el filtro).
# --------------------------------------------------------------------------------------
DOCUMENTOS = {
    "faq_atencion_cliente.pdf": dict(
        tipo="faq", titulo="FAQ de atención al cliente", departamento="Atención al cliente",
        version="3", fecha="2026-01-15", vigente=True, producto="general"),
    "politica_vacaciones_v1.pdf": dict(
        tipo="politica", titulo="Política de vacaciones (versión 1, sustituida)",
        departamento="Recursos Humanos", version="1", fecha="2024-01-01", vigente=False,
        producto="general"),
    "politica_vacaciones_v2.pdf": dict(
        tipo="politica", titulo="Política de vacaciones (versión 2, vigente)",
        departamento="Recursos Humanos", version="2", fecha="2026-01-01", vigente=True,
        producto="general"),
    "politica_teletrabajo.pdf": dict(
        tipo="politica", titulo="Política de teletrabajo",
        departamento="Recursos Humanos", version="1", fecha="2026-03-01", vigente=True,
        producto="general"),
    "politica_gastos_viaje.pdf": dict(
        tipo="politica", titulo="Política de gastos de viaje",
        departamento="Recursos Humanos", version="1", fecha="2026-02-01", vigente=True,
        producto="general"),
    "manual_ac200.pdf": dict(
        tipo="manual", titulo="Manual del termostato AC-200", departamento="Soporte técnico",
        version="4", fecha="2026-02-10", vigente=True, producto="AC-200"),
    "manual_ac300.pdf": dict(
        tipo="manual", titulo="Manual del termostato AC-300", departamento="Soporte técnico",
        version="3", fecha="2026-03-05", vigente=True, producto="AC-300"),
    "contrato_mantenimiento.pdf": dict(
        tipo="contrato", titulo="Contrato de mantenimiento (modelo)", departamento="Servicio técnico",
        version="2", fecha="2026-03-01", vigente=True, producto="general"),
    "hoja_garantia_escaneada.pdf": dict(
        tipo="garantia", titulo="Hoja de garantía escaneada (AC-200)", departamento="Atención al cliente",
        version="1", fecha="2026-03-14", vigente=True, producto="AC-200"),
}
