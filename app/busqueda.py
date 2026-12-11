import re
import unicodedata

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

from ingesta import config


def _tokens(texto: str) -> list[str]:
    """Minúsculas, sin acentos; conserva códigos como 'e-12' o 'ac-200' enteros."""
    sin_acentos = "".join(c for c in unicodedata.normalize("NFD", texto.casefold())
                          if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", sin_acentos)


def buscar_bm25(chunks: list[dict], pregunta: str, k: int = 4,
                producto: str | None = None) -> list[tuple[Document, float]]:
    """Ranking por palabras exactas (BM25) entre los fragmentos vigentes. Más puntuación = mejor.
    Con producto, solo cuentan los de ese modelo y los 'general'."""
    vigentes = [c for c in chunks if c["metadata"].get("vigente")
                and (not producto or c["metadata"].get("producto") in (producto, "general"))]
    bm25 = BM25Okapi([_tokens(c["texto"]) for c in vigentes])
    puntos = bm25.get_scores(_tokens(pregunta))
    orden = sorted(zip(vigentes, puntos), key=lambda par: par[1], reverse=True)[:k]
    return [(Document(page_content=c["texto"], metadata=c["metadata"]), float(p))
            for c, p in orden if p > 0]


def fusionar_rrf(rankings: list[list[tuple[Document, float]]], k: int = 4,
                 c: int = 60) -> list[tuple[Document, float]]:
    """Mezcla rankings por posición (Reciprocal Rank Fusion). Más puntuación = mejor."""
    puntos: dict[str, float] = {}
    documentos: dict[str, Document] = {}
    for ranking in rankings:
        for posicion, (doc, _) in enumerate(ranking, start=1):
            id_chunk = doc.metadata["chunk_id"]
            puntos[id_chunk] = puntos.get(id_chunk, 0.0) + 1 / (c + posicion)
            documentos.setdefault(id_chunk, doc)
    mejores = sorted(puntos, key=puntos.get, reverse=True)[:k]
    return [(documentos[i], puntos[i]) for i in mejores]


def recuperar_hibrido(vectores: list[tuple[Document, float]], chunks: list[dict], pregunta: str,
                      k: int = 4, umbral: float = config.UMBRAL_DISTANCIA,
                      producto: str | None = None) -> list[tuple[Document, float]]:
    """Puerta del umbral (mejor distancia vectorial) + fusión de vectores y BM25. [] = sin evidencia.
    `vectores` debe haberse buscado con el mismo `producto` que se pasa aquí."""
    if not vectores or min(dist for _, dist in vectores) > umbral:
        return []
    return fusionar_rrf([vectores, buscar_bm25(chunks, pregunta, k=len(vectores), producto=producto)], k=k)


def detectar_producto(pregunta: str) -> str | None:
    """'AC-200' o 'AC-300' si la pregunta menciona exactamente un modelo; None si ninguno o ambos."""
    modelos = set(re.findall(r"\bac[\s-]?(200|300)\b", pregunta.casefold()))
    return f"AC-{modelos.pop()}" if len(modelos) == 1 else None


def reordenar(reranker, pregunta: str, candidatos: list[tuple[Document, float]],
              k: int = 4) -> list[tuple[Document, float]]:
    """Puntúa cada pareja (pregunta, fragmento) con un cross-encoder. Más puntuación = más relevante."""
    if not candidatos:
        return []
    puntos = list(reranker.rerank(pregunta, [doc.page_content for doc, _ in candidatos]))
    orden = sorted(zip(candidatos, puntos), key=lambda par: par[1], reverse=True)[:k]
    return [(doc, float(p)) for (doc, _), p in orden]


def filtrar_por_puntuacion(reordenados: list[tuple[Document, float]],
                           umbral: float = config.UMBRAL_RERANKER) -> list[tuple[Document, float]]:
    """Se queda con los fragmentos cuya puntuación del reranker llega al umbral. Vacío = no llamar a Claude."""
    return [(doc, p) for doc, p in reordenados if p >= umbral]
