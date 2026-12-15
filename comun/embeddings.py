"""Embeddings (texto -> vector). Los usan la ingesta (al indexar) y la API (al buscar)."""
import os
from pathlib import Path

from langchain_core.embeddings import Embeddings

from comun.cpu import hilos_disponibles
from ingesta import config


class EmbeddingsLocales(Embeddings):
    """Embeddings calculados en tu ordenador con fastembed (sin cuentas ni tarjeta)."""

    def __init__(self, modelo: str, carpeta_modelos: Path):
        from fastembed import TextEmbedding      # import aquí: solo se carga si se usa el modo local
        self._modelo = TextEmbedding(model_name=modelo, cache_dir=str(carpeta_modelos),
                                     threads=hilos_disponibles())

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
