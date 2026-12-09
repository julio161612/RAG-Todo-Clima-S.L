# Asistente de documentación interna (RAG)

Chat que responde preguntas sobre los documentos de **Todo Clima S.L.** y **cita el documento y la página** de origen.

> **Todo Clima S.L. es una empresa ficticia** creada para este proyecto de demostración. Los documentos, productos y datos son inventados.

*(README en construcción: se completará con el diagrama de arquitectura y la URL desplegada.)*

## Estado del proyecto

| Fase | Contenido | Estado |
|---|---|---|
| 0 | Estructura del repositorio y documentos de ejemplo | Hecho |
| 1 | Ingesta: carga, limpieza, metadatos, chunking, embeddings, Chroma | Hecho (probado con embeddings falsos) |
| 2 | Consulta: retriever, prompt, LLM y respuesta con fuente | Pendiente |
| 3 | API con FastAPI y chat web | Pendiente |
| 4 | Búsqueda híbrida, reranking y 20 preguntas de evaluación | Pendiente |
| 5 | Docker | Pendiente |
| 6 | GitHub Actions y despliegue en Cloud Run | Pendiente |
| 7 | README final, diagrama y URL | Pendiente |

## Estructura

```
app/         API (FastAPI) y chat web
ingesta/     Script que prepara el índice a partir de los PDFs
data/pdfs/   Documentos de Todo Clima S.L.
evals/       Preguntas de evaluación y script de medición
scripts/     Generador de los documentos de ejemplo
```

## Configuración

1. Copia `.env.example` como `.env` y rellena tus claves (no se sube a GitHub).
2. Las claves en producción se guardan como secretos de GitHub y del proveedor cloud, nunca en el código.

## Documentos de ejemplo (todos ficticios)

Todo Clima S.L. **no existe**: los documentos se generan con los scripts de `scripts/` para poder probar el sistema.
Cada tipo se eligió para justificar una decisión técnica:

| Documento | Tipo | Decisión que justifica |
|---|---|---|
| `faq_atencion_cliente.pdf` | FAQs cortas | Chunks pequeños: una pregunta + su respuesta |
| `politica_vacaciones_v1/v2.pdf` | Política interna (2 versiones) | Metadato `versión` y filtro por la versión vigente |
| `politica_teletrabajo.pdf`, `politica_gastos_viaje.pdf` | Políticas medianas | Chunks de tamaño medio |
| `manual_ac200.pdf`, `manual_ac300.pdf` | Manuales largos | Chunks grandes; **E-12 y E-47 significan cosas distintas en cada modelo** → búsqueda híbrida (BM25) + filtro por modelo |
| `contrato_mantenimiento.pdf` | Contrato por cláusulas | Chunks grandes que no cortan una cláusula |
| `hoja_garantia_escaneada.pdf` | Escaneado (solo imagen) | OCR (Tesseract) cuando el PDF no tiene texto |

Regenerar: `python scripts/generar_documentos.py` y `python scripts/doc_garantia.py`.

## Fase 1: ingesta

```
pip install -r requirements.txt
python -m ingesta.ingestar --solo-chunks   # ver cómo se trocean los documentos (sin claves)
python -m ingesta.ingestar                 # ingesta incremental: embeddings (OpenAI) + Chroma + chunks.jsonl
python -m ingesta.ingestar --forzar        # reconstruir todo desde cero
```

Decisiones (y alternativas descartadas):
- **Chunking por tipo de documento**: FAQs → una pregunta con su respuesta por chunk; políticas y contrato → corte por apartado/cláusula; manuales → chunks grandes con ~13 % de solapamiento. Descartado: un tamaño único para todo, porque parte respuestas de FAQ o mezcla preguntas distintas.
- **Prefijo de contexto en cada chunk** (`[Manual del termostato AC-300]`): evita confundir E-12 del AC-200 con E-12 del AC-300.
- **OCR solo como respaldo**: si una página no tiene texto, se pasa Tesseract. Descartado: OCR a todo, por lento y menos fiable que el texto digital.
- **Ingesta incremental por hash (SHA-256)**: solo se recalcula lo que cambia, así no se pagan embeddings de más.
- **Metadatos en un manifiesto** (`ingesta/config.py`) en vez de adivinarlos con expresiones regulares: más fiable; permite filtrar por `vigente`, `tipo` o `producto`.
