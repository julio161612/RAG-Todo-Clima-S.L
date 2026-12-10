"""Ingesta de documentos: PDF -> texto -> limpieza -> metadatos -> chunks -> embeddings -> índices.

Uso (desde la raíz del repositorio):
    python -m ingesta.ingestar              # ingesta incremental (solo lo que ha cambiado)
    python -m ingesta.ingestar --forzar     # reconstruye todo desde cero
    python -m ingesta.ingestar --solo-chunks  # solo trocea y muestra los chunks (no usa claves)

Variables de entorno:
    OPENAI_API_KEY   clave de OpenAI para los embeddings (en el archivo .env, nunca en el código)
    EMBEDDINGS=fake  usa embeddings falsos para pruebas sin gastar nada
    INDEX_DIR        carpeta donde se guarda el índice (por defecto chroma_db/)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import unicodedata
from collections import Counter
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from ingesta import config

MIN_CARACTERES_PAGINA = 30   # si una página tiene menos texto que esto, se considera escaneada


# ======================================================================================
# 1. CARGA (loader) con respaldo de OCR
# ======================================================================================
def _ocr_pagina(pdf, num_pagina: int) -> str | None:
    """OCR de una página de un PDF ya abierto con pymupdf. Devuelve None si no hay OCR."""
    try:
        import pytesseract
        from PIL import Image
        import io

        if pdf is None:
            raise RuntimeError("no se pudo abrir el PDF con pymupdf")
        pix = pdf[num_pagina].get_pixmap(dpi=200)
        imagen = Image.open(io.BytesIO(pix.tobytes("png")))
        return pytesseract.image_to_string(imagen, lang="spa")
    except Exception as e:  # Tesseract no instalado, idioma 'spa' ausente, etc.
        print(f"  ! OCR no disponible ({type(e).__name__}: {e}). Página {num_pagina + 1} sin texto.")
        return None


def cargar_pdf(ruta: Path) -> list[dict]:
    """Devuelve una lista de páginas: {'pagina': n (desde 1), 'texto': ..., 'ocr': bool}."""
    lector = PdfReader(str(ruta))
    try:
        import pymupdf
        pdf = pymupdf.open(ruta)        # se abre UNA vez para todas las páginas con OCR
    except Exception:
        pdf = None
    paginas = []
    try:
        for i, pagina in enumerate(lector.pages):
            texto = pagina.extract_text() or ""
            usa_ocr = False
            if len(texto.strip()) < MIN_CARACTERES_PAGINA:
                ocr = _ocr_pagina(pdf, i)
                if ocr:
                    texto, usa_ocr = ocr, True
            paginas.append({"pagina": i + 1, "texto": texto, "ocr": usa_ocr})
    finally:
        if pdf is not None:
            pdf.close()
    return paginas


# ======================================================================================
# 2. LIMPIEZA
# ======================================================================================
_RE_PAGINA = re.compile(r"^\s*P[áa]gina\s+\d+\s+de\s+\d+\s*$", re.IGNORECASE | re.MULTILINE)


def _normalizar_linea(linea: str) -> str:
    """Para comparar líneas entre páginas ignorando los números ('Página 1 de 3' == 'Página 2 de 3')."""
    return re.sub(r"\d+", "#", linea.strip())


def quitar_cabeceras_y_pies(paginas: list[dict]) -> None:
    """Elimina las líneas que se repiten en la mayoría de las páginas (cabecera y pie)."""
    if len(paginas) < 2:
        return
    cuenta = Counter()
    for p in paginas:
        vistas = {_normalizar_linea(l) for l in p["texto"].splitlines() if l.strip()}
        cuenta.update(vistas)
    umbral = max(2, int(len(paginas) * 0.6 + 0.999))
    repetidas = {l for l, n in cuenta.items() if n >= umbral and len(l) > 3}
    for p in paginas:
        p["texto"] = "\n".join(
            l for l in p["texto"].splitlines() if _normalizar_linea(l) not in repetidas)


def limpiar_texto(texto: str, ocr: bool = False) -> str:
    texto = unicodedata.normalize("NFC", texto)
    texto = texto.replace(" ", " ").replace("​", "")
    texto = _RE_PAGINA.sub("", texto)                                   # "Página N de M"
    texto = re.sub(r"([a-záéíóúñ])-\n([a-záéíóúñ])", r"\1\2", texto)    # palabras partidas con guion
    if ocr:                                                              # errores típicos del OCR
        texto = re.sub(r"\bN[?2eº°]{1,2}(?=\s+(?:de\b|\d))", "Nº", texto)
    texto = re.sub(r"[ \t]+", " ", texto)                                # espacios repetidos
    texto = re.sub(r" *\n *", "\n", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


# ======================================================================================
# 3. METADATOS + 4. CHUNKING
# ======================================================================================
def _trocear_faq(texto: str) -> list[Document]:
    """FAQ: un chunk por pregunta + su respuesta, con el apartado como contexto.

    Se hace a mano (en vez de dejar que el splitter fusione preguntas hasta llenar el tamaño)
    porque una pregunta y su respuesta forman una unidad que no conviene mezclar con otra.
    """
    docs, seccion, actual, inicio, pos = [], "", None, 0, 0

    def cerrar():
        if actual:
            cuerpo = "\n".join(actual).strip()
            docs.append(Document(page_content=f"(Apartado: {seccion})\n{cuerpo}" if seccion else cuerpo,
                                 metadata={"start_index": inicio}))

    for linea in texto.split("\n"):
        if linea.startswith("¿"):
            cerrar()
            actual, inicio = [linea], pos
        elif re.match(r"^\d+\. [A-ZÁÉÍÓÚ].{0,50}$", linea):     # título de apartado: "2. Garantía"
            cerrar()
            actual, seccion = None, re.sub(r"^\d+\.\s*", "", linea)
        elif actual is not None:
            actual.append(linea)
        pos += len(linea) + 1
    cerrar()
    return docs


def trocear(nombre: str, paginas: list[dict]) -> list[Document]:
    """Une las páginas limpias, trocea según el tipo de documento y asigna metadatos a cada chunk."""
    meta_doc = config.DOCUMENTOS[nombre]
    params = config.CHUNKING[meta_doc["tipo"]]

    # Se unen las páginas recordando dónde empieza cada una, para saber luego de qué página sale cada chunk.
    texto_total, inicios = "", []
    for p in paginas:
        inicios.append((len(texto_total), p["pagina"]))
        texto_total += p["texto"] + "\n"

    if meta_doc["tipo"] == "faq":
        docs = _trocear_faq(texto_total)
    else:
        splitter = RecursiveCharacterTextSplitter(add_start_index=True, **params)
        docs = splitter.create_documents([texto_total])

    def pagina_de(offset: int) -> int:
        pag = inicios[0][1]
        for ini, num in inicios:
            if ini <= offset:
                pag = num
        return pag

    base = {k: v for k, v in meta_doc.items()}          # tipo, titulo, departamento, version, ...
    hash_doc = None
    chunks = []
    n = 0
    for d in docs:
        contenido = d.page_content.strip()
        if not contenido:
            continue
        meta = dict(base)
        meta.update(source=nombre, pagina=pagina_de(d.metadata["start_index"]),
                    ocr=any(p["ocr"] for p in paginas), chunk_id=f"{nombre}::{n}")
        # Prefijo de contexto: el chunk "recuerda" de qué documento viene. Así una búsqueda por
        # "E-12 AC-300" encuentra el manual correcto aunque el chunk no repita el nombre del modelo.
        texto = f"[{meta_doc['titulo']}]\n{contenido}"
        chunks.append(Document(page_content=texto, metadata=meta))
        n += 1
    return chunks


def procesar_pdf(ruta: Path) -> list[Document]:
    paginas = cargar_pdf(ruta)
    quitar_cabeceras_y_pies(paginas)
    for p in paginas:
        p["texto"] = limpiar_texto(p["texto"], ocr=p["ocr"])
    return trocear(ruta.name, paginas)


# ======================================================================================
# 5. EMBEDDINGS + ÍNDICES (Chroma para significado, chunks.jsonl para BM25)
# ======================================================================================
class EmbeddingsLocales(Embeddings):
    """Embeddings calculados en tu ordenador con fastembed (sin cuentas ni tarjeta)."""

    def __init__(self, modelo: str, carpeta_modelos: Path):
        from fastembed import TextEmbedding      # import aquí: solo se carga si se usa el modo local
        self._modelo = TextEmbedding(model_name=modelo, cache_dir=str(carpeta_modelos))

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [vector.tolist() for vector in self._modelo.passage_embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        return next(iter(self._modelo.query_embed(text))).tolist()


def crear_embeddings():
    modo = os.getenv("EMBEDDINGS", "local").lower()    # por defecto: local (sin claves)
    if modo == "fake":
        from langchain_core.embeddings import DeterministicFakeEmbedding
        print("  (usando embeddings FALSOS: solo para pruebas)")
        return DeterministicFakeEmbedding(size=256)
    if modo == "openai":
        from langchain_openai import OpenAIEmbeddings
        if not os.getenv("OPENAI_API_KEY"):
            raise SystemExit("Falta OPENAI_API_KEY. Copia .env.example como .env y pon tu clave.")
        return OpenAIEmbeddings(model=config.MODELO_EMBEDDINGS)
    print(f"  (usando embeddings LOCALES: {config.MODELO_EMBEDDINGS_LOCAL})")
    return EmbeddingsLocales(config.MODELO_EMBEDDINGS_LOCAL, config.DIR_MODELOS)


def sha256(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def leer_json(ruta: Path, defecto):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else defecto


def leer_chunks(ruta: Path) -> list[dict]:
    if not ruta.exists():
        return []
    return [json.loads(l) for l in ruta.read_text(encoding="utf-8").splitlines() if l.strip()]


def escribir_chunks(ruta: Path, chunks: list[dict]) -> None:
    texto = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in chunks)
    escribir_atomico(ruta, texto)


def escribir_atomico(ruta: Path, texto: str) -> None:
    tmp = ruta.with_name(ruta.name + ".tmp")
    try:
        with tmp.open("w", encoding="utf-8") as f:
            f.write(texto)
            f.flush()                       # vacía el buffer de Python hacia el sistema
            os.fsync(f.fileno())            # obliga al sistema a grabarlo en disco
        os.replace(tmp, ruta)               # renombrado atómico: sustituye al antiguo
    except BaseException:
        tmp.unlink(missing_ok=True)         # no dejar basura si algo falló
        raise


def huella_config(modo: str) -> str:
    modelo = {"fake": "fake-256",
              "local": config.MODELO_EMBEDDINGS_LOCAL,
              "openai": config.MODELO_EMBEDDINGS}[modo]
    ajustes = {"modelo": modelo, "chunking": config.CHUNKING,
               "documentos": config.DOCUMENTOS, "limpieza": config.VERSION_LIMPIEZA}
    texto = json.dumps(ajustes, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Ingesta de documentos de Todo Clima S.L.")
    ap.add_argument("--forzar", action="store_true", help="reconstruir todo desde cero")
    ap.add_argument("--solo-chunks", action="store_true", help="solo trocear y mostrar (sin embeddings)")
    args = ap.parse_args()

    try:
        from dotenv import load_dotenv
        load_dotenv(config.RAIZ / ".env")
    except ImportError:
        pass

    dir_indice = Path(os.getenv("INDEX_DIR", config.DIR_INDICE))
    pdfs = sorted(config.DIR_PDFS.glob("*.pdf"))
    desconocidos = [p.name for p in pdfs if p.name not in config.DOCUMENTOS]
    if desconocidos:
        raise SystemExit(f"PDF sin metadatos en ingesta/config.py: {desconocidos}")

    if args.solo_chunks:
        for ruta in pdfs:
            chunks = procesar_pdf(ruta)
            print(f"\n=== {ruta.name}: {len(chunks)} chunks ===")
            for c in chunks:
                print(f"--- {c.metadata['chunk_id']} (pág. {c.metadata['pagina']}, {len(c.page_content)} car.)")
                print(c.page_content)
        return

    modo = os.getenv("EMBEDDINGS", "local").lower()
    huella = huella_config(modo)
    ruta_huella = dir_indice / "config_indice.json"
    cambio_config = leer_json(ruta_huella, {}).get("huella") != huella

    if cambio_config and not args.forzar and dir_indice.exists():
        print("! La configuración cambió (o el índice no tiene huella): se reconstruye todo.")
    if (args.forzar or cambio_config) and dir_indice.exists():
        shutil.rmtree(dir_indice)
    dir_indice.mkdir(parents=True, exist_ok=True)
    ruta_estado = dir_indice / "estado.json"
    ruta_chunks = dir_indice / "chunks.jsonl"
    estado = leer_json(ruta_estado, {})              # {nombre_pdf: hash}
    todos = leer_chunks(ruta_chunks)

    from langchain_chroma import Chroma
    vectores = Chroma(collection_name=config.NOMBRE_COLECCION, persist_directory=str(dir_indice),
                      embedding_function=crear_embeddings())

    # Documentos que ya no existen: se eliminan del índice.
    existentes = {p.name for p in pdfs}
    for nombre in list(estado):
        if nombre not in existentes:
            print(f"- Eliminado del índice: {nombre}")
            vectores.delete(where={"source": nombre})
            todos = [c for c in todos if c["metadata"]["source"] != nombre]
            del estado[nombre]

    nuevos = cambiados = sin_cambios = 0
    fallos = []
    for ruta in pdfs:
        h = sha256(ruta)
        if estado.get(ruta.name) == h:
            sin_cambios += 1
            print(f"= Sin cambios: {ruta.name}")
            continue
        es_nuevo = ruta.name not in estado
        print(f"+ {'Nuevo' if es_nuevo else 'Modificado'}: {ruta.name}")
        try:
            chunks = procesar_pdf(ruta)                     # 1º lo que puede fallar
            for c in chunks:
                c.metadata["hash"] = h
            if not es_nuevo:                                # 2º borrar lo antiguo, ya con el nuevo listo
                vectores.delete(where={"source": ruta.name})
                todos = [c for c in todos if c["metadata"]["source"] != ruta.name]
            vectores.add_documents(chunks, ids=[c.metadata["chunk_id"] for c in chunks])
        except Exception as e:
            print(f"  ✘ FALLO en {ruta.name}: {type(e).__name__}: {e}")
            fallos.append(ruta.name)
            continue
        todos += [{"id": c.metadata["chunk_id"], "texto": c.page_content, "metadata": c.metadata}
                  for c in chunks]
        estado[ruta.name] = h
        nuevos += es_nuevo
        cambiados += not es_nuevo
        print(f"    {len(chunks)} chunks")

    # El índice BM25 se reconstruye al arrancar la API desde chunks.jsonl (es rápido y es texto plano).
    escribir_chunks(ruta_chunks, todos)
    escribir_atomico(ruta_estado, json.dumps(estado, indent=2, ensure_ascii=False))
    escribir_atomico(ruta_huella, json.dumps({"huella": huella, "modo": modo}, indent=2))
    print(f"\nListo: {nuevos} nuevos, {cambiados} modificados, {sin_cambios} sin cambios. "
          f"Total de chunks: {len(todos)}. Índice en: {dir_indice}")
    if fallos:
        print(f"\n✘ {len(fallos)} PDF con fallo: {fallos}. Se reintentarán en la próxima ejecución.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
