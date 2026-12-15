# Asistente de documentación interna (RAG)

[![CI](https://github.com/julio161612/RAG-Todo-Clima-S.L/actions/workflows/ci.yml/badge.svg)](https://github.com/julio161612/RAG-Todo-Clima-S.L/actions/workflows/ci.yml)

Chat que responde preguntas sobre los documentos internos de **Todo Clima S.L.** (manuales, políticas, contrato, un PDF escaneado) y **cita el documento y la página** de cada afirmación. Si la respuesta no está en los documentos, dice que no la tiene en lugar de inventarla.

## Pruébalo (sin clave ni registro)

**https://todoclima-api-608778762716.europe-west1.run.app**

La primera visita puede tardar hasta ~50 s si el servicio estaba apagado (arranque en frío); después responde en segundos. La página trae 4 ejemplos, cada uno enseña un comportamiento distinto:

| Ejemplo | Qué demuestra |
|---|---|
| ¿Cuántos días de vacaciones tengo al año? | Hay dos versiones de la política: usa la vigente (v2), no la antigua |
| ¿Qué significa el error E-12 en el AC-200? | El código E-12 significa cosas distintas en el AC-200 y el AC-300: filtra por modelo y cita manual y página |
| ¿Qué garantía tiene el AC-300? | Dos documentos se contradicen (36 y 24 meses): la respuesta lo avisa y cita ambos |
| ¿Cuál es la capital de Francia? | Fuera de tema: se corta antes de llamar al modelo (0 tokens, 0 $) |

## Cómo funciona

```
 pregunta
    │
    ▼
 detectar modelo (AC-200 / AC-300) ─────────────┐
    │                                           │ filtro
    ▼                                           ▼
 búsqueda por vectores (Chroma, solo documentos vigentes)
    │  si ni el mejor fragmento es cercano ─► "No tengo información" (sin llamar a Claude)
    ▼
 + búsqueda por palabras exactas (BM25) ─► fusión RRF ─► 5 candidatos
    ▼
 reranker (cross-encoder): puntúa cada pareja pregunta-fragmento
    │  si ninguno llega al umbral ─► "No tengo información" (sin llamar a Claude)
    ▼
 Claude (Sonnet 5.5) redacta con los fragmentos numerados [1] [2]…
    ▼
 el código verifica cada cita [n] y la convierte en documento + página
```

| Etapa | Qué hace | Por qué así |
|---|---|---|
| Filtro por vigencia y modelo | Solo busca en documentos vigentes y del modelo mencionado (más los generales) | El filtro va **dentro** de Chroma, no después: no se pierde sitio en el top-k con documentos que ya sabíamos que sobraban |
| Vectores + BM25 | Los vectores entienden el significado; BM25 acierta códigos exactos como `E-12` | Solo vectores confundía códigos parecidos; se fusionan por posición (RRF), sin mezclar escalas distintas |
| Reranker | Modelo `bge-reranker-v2-m3` (int8) que lee pregunta y fragmento juntos | Corta lo que parece relevante pero no lo es, y decide cuándo no hay evidencia |
| Citas verificadas | Claude cita con `[n]`; el código comprueba que ese `n` existe y lo traduce a documento y página | El documento y la página no los escribe el modelo, así que no puede inventarlos |

## Decisiones y alternativas descartadas

- **Claude Sonnet 5.5 para redactar; embeddings y reranker locales.** Los modelos de búsqueda corren dentro de la imagen (sin cuentas ni coste por consulta); solo la redacción cuesta dinero. Descartado: embeddings de pago, por coste y dependencia sin ganancia clara en esta escala.
- **Umbrales calibrados con datos, no a ojo.** El umbral del reranker (−4,0) se eligió mirando las preguntas de desarrollo: el fragmento necesario con peor nota sacó −0,04 y la pregunta sin respuesta con mejor nota sacó −6,34; se escogió un punto sesgado a dejar pasar, porque un corte falso es peor que un paso falso. La justificación está comentada en `ingesta/config.py`.
- **Chunking por tipo de documento** (FAQs, políticas, manuales, contrato) en vez de un tamaño único, que parte respuestas o mezcla preguntas distintas.
- **Sin memoria entre turnos (por ahora).** Cada pregunta se responde por separado; se midió el coste de esta decisión con la pregunta de seguimiento P20 (ver límites).
- **Despliegue sin claves guardadas:** GitHub Actions se identifica ante Google con Workload Identity Federation, restringido a este repositorio y a la rama `main`. Descartado: una clave JSON de cuenta de servicio en los secretos de GitHub.

## Resultados de la evaluación

20 preguntas de 9 tipos (directa, versión, código de error, código ambiguo, conflicto entre documentos, OCR, sin respuesta, sin respuesta plausible y seguimiento). Cada una se ejecuta **3 veces** y solo cuenta si las 3 salen bien. 15 son de desarrollo (con ellas se ajustaron los umbrales) y **5 están reservadas**: no se miraron al ajustar nada.

| Conjunto | Versión base | Versión final |
|---|---|---|
| Desarrollo (14 preguntas, sin P20) | 13 / 14 | **14 / 14** |
| Reservadas (5 preguntas) | — | **5 / 5** |
| Tokens gastados en el desarrollo | 77.001 | **58.190 (−24 %)** |

Límites que conviene saber:
- Son 20 preguntas sobre 9 documentos: sirve para detectar regresiones y justificar decisiones, **no** para afirmar una precisión general.
- **P20 («¿Y si es el AC-200?») falla a propósito** y está excluida del porcentaje: sin memoria entre turnos, Claude pide aclaración (no inventa nada), pero la regla exige la frase exacta de abstención. Se rediseñará si se implementa memoria.
- La base falló además P13 (datos y fuentes); la versión final la acierta.
- La evaluación con Claude cuesta dinero, así que se lanza a mano, no en el CI.

Resultados guardados en [`evals/resultados/`](evals/resultados) y preguntas en [`evals/preguntas.json`](evals/preguntas.json).

## Especificaciones medidas (demo en Cloud Run)

| Qué | Valor | Muestras |
|---|---|---|
| Pregunta normal con respuesta (E-12) | **~3,5 s** (búsqueda 0,05 s + reranker 1,9 s + Claude 1,3–1,6 s) | 3 |
| Antes de optimizar (2 CPU) | ~9,3 s | 2 |
| Pregunta fuera de tema | ~0,2 s, 0 tokens, 0 $ | varias |
| `/health` | ~0,17 s | varias |
| Arranque en frío (instancia apagada) | 38–50 s | 4 |
| Coste por pregunta respondida | ~0,005 $ (≈2.300 tokens de entrada, ≈130 de salida) | — |
| Recursos | 8 vCPU, 8 GiB, 1 instancia máxima, región `europe-west1` | — |

Qué se hizo para bajar de 9,3 s a ~3,5 s: se midió el tiempo por etapa (el reranker era el 80 %), se probaron 2, 4 y 8 CPU (7,2 s → 4,6 s → 3,3 s) y se ajustaron los hilos del reranker a la cuota de CPU del contenedor. **Descartado con datos:** reducir a 3 candidatos (pierde una fuente en desarrollo), usar Haiku (ahorra 0,2–0,9 s y cambia la calidad), mostrar la respuesta por streaming (Claude ya solo tarda ~1,3 s y las citas se verifican con la respuesta completa) y cachear respuestas (dejarían de ser reales).

### Límites de la demo (para acotar el gasto)

- 10 preguntas por hora y visitante (respuesta 429 con `Retry-After`) y 100 llamadas a Claude al día en total; las preguntas fuera de tema no cuentan porque no cuestan nada.
- Preguntas de hasta 500 caracteres. La IP del visitante es el último valor de `X-Forwarded-For` (comprobado en Cloud Run real que no se puede falsear).
- Techo duro de gasto: el límite mensual de la cuenta de Anthropic; además hay una alerta de presupuesto en Google Cloud. Los contadores viven en memoria y se reinician con la instancia.
- Un despertador (Cloud Scheduler, cada 5 min) reduce los arranques en frío, pero no los garantiza evitar.

## Ingeniería

- **72 pruebas automáticas** (`pytest`) con dobles de prueba para el reranker y para Claude: no gastan dinero ni necesitan clave. Se validaron con **pruebas de mutación**: se rompe el código a propósito y se comprueba que algún test falla (así se encontraron y arreglaron tests que pasaban por casualidad).
- **CI/CD** en [`.github/workflows/ci.yml`](.github/workflows/ci.yml): en cada push, `pruebas` → `imagen` (se construye en una máquina limpia, arranca sin red y responde) → `desplegar` (solo en `main`). El CI no usa claves reales.
- **Docker multietapa:** la etapa de ingesta (OCR, lector de PDF) no se despliega; la imagen final solo lleva lo que necesita la API, con los modelos ya descargados y sin acceso a internet para arrancar.
- **Registros útiles:** cada pregunta escribe el tiempo de búsqueda, reranker y Claude, y los errores de Anthropic se traducen a respuestas HTTP claras sin filtrar detalles al visitante.

## Limitaciones conocidas

- Sin memoria entre turnos: no entiende «¿y si es el AC-200?» sin repetir el contexto.
- Pocos documentos (9): el rendimiento con miles de documentos reales no está medido (la búsqueda BM25 se reconstruye en cada pregunta; con este tamaño cuesta ~30 ms).
- Idioma: español. Modelos de búsqueda elegidos para español.
- Contadores de límites en memoria: con más de una instancia no serían globales (la demo usa una).
- La interfaz no tiene pruebas automáticas; se comprobó con capturas y un servidor simulado, no en móviles reales.

## Ejecutarlo en local

Necesitas Python 3.12 y una clave de Anthropic.

```
python -m venv .venv && .venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                                   # y escribe tu ANTHROPIC_API_KEY
python -m ingesta.ingestar                             # crea el índice (la 1.ª vez descarga los modelos)
uvicorn app.api:app --reload                           # chat en http://localhost:8000
python -m app.consulta "¿Qué significa el error E-12 en el AC-200?"   # o desde la terminal
```

Con Docker (el índice y los modelos se construyen dentro de la imagen):

```
docker build -t todoclima-api .
docker run -p 8080:8080 -e ANTHROPIC_API_KEY=tu-clave todoclima-api     # http://localhost:8080
```

Pruebas: `pip install -r requirements-dev.txt && pytest`.

## Estructura

```
app/         API (FastAPI), búsqueda, consulta a Claude, límites y la página del chat
comun/       Utilidades compartidas (embeddings, lectura de archivos, CPU disponible)
ingesta/     Prepara el índice a partir de los PDF (limpieza, OCR, chunking, embeddings, Chroma)
data/pdfs/   Documentos de Todo Clima S.L.
evals/       20 preguntas de evaluación, medición y resultados
tests/       72 pruebas
scripts/     Generador de los documentos de ejemplo
```

## Documentos de ejemplo

Se generan con los scripts de `scripts/` (`python scripts/generar_documentos.py` y `python scripts/doc_garantia.py`). Cada tipo se eligió para justificar una decisión técnica:

| Documento | Tipo | Decisión que justifica |
|---|---|---|
| `faq_atencion_cliente.pdf` | FAQs cortas | Chunks pequeños: una pregunta + su respuesta |
| `politica_vacaciones_v1/v2.pdf` | Política interna (2 versiones) | Metadato `versión` y filtro por la versión vigente |
| `politica_teletrabajo.pdf`, `politica_gastos_viaje.pdf` | Políticas medianas | Chunks de tamaño medio |
| `manual_ac200.pdf`, `manual_ac300.pdf` | Manuales largos | Chunks grandes; **E-12 y E-47 significan cosas distintas en cada modelo** → búsqueda híbrida (BM25) + filtro por modelo |
| `contrato_mantenimiento.pdf` | Contrato por cláusulas | Chunks grandes que no cortan una cláusula |
| `hoja_garantia_escaneada.pdf` | Escaneado (solo imagen) | OCR (Tesseract) cuando el PDF no tiene texto |

## Ingesta

```
python -m ingesta.ingestar --solo-chunks   # ver cómo se trocean los documentos (sin claves)
python -m ingesta.ingestar                 # ingesta incremental: embeddings locales + Chroma + chunks.jsonl
python -m ingesta.ingestar --forzar        # reconstruir todo desde cero
```

- **Chunking por tipo de documento**: FAQs → una pregunta con su respuesta por chunk; políticas y contrato → corte por apartado/cláusula; manuales → chunks grandes con ~13 % de solapamiento.
- **Prefijo de contexto en cada chunk** (`[Manual del termostato AC-300]`): evita confundir E-12 del AC-200 con E-12 del AC-300.
- **OCR solo como respaldo**: si una página no tiene texto, se pasa Tesseract. Descartado: OCR a todo, por lento y menos fiable que el texto digital.
- **Ingesta incremental por hash (SHA-256)**: solo se recalcula lo que cambia.
- **Metadatos en un manifiesto** (`ingesta/config.py`) en vez de adivinarlos con expresiones regulares: permite filtrar por `vigente`, `tipo` o `producto`.
- **Embeddings locales** (`jina-embeddings-v2-base-es`, vía fastembed): sin claves ni coste por consulta.
