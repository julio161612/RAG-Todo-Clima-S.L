"""Dobles de prueba compartidos por los tests de la API (piezas falsas que sustituyen a las reales)."""
from types import SimpleNamespace

from langchain_core.documents import Document


class FalsoReranker:
    """Devuelve la puntuación que le damos a cada fragmento (el real pesa ~500 MB)."""

    def __init__(self, puntos):
        self.puntos = puntos

    def rerank(self, pregunta, textos):
        return (p for p in self.puntos)


class FalsoCliente:
    """Imita a anthropic.Anthropic: apunta con qué lo llamaron y devuelve una respuesta fija.
    Con `error`, lanza esa excepción en vez de responder."""

    def __init__(self, texto="El sensor está averiado [1].", entrada=1823, salida=137, error=None):
        self.llamadas = []
        self.error = error
        self._respuesta = SimpleNamespace(
            content=[SimpleNamespace(type="text", text=texto)],
            usage=SimpleNamespace(input_tokens=entrada, output_tokens=salida),
            stop_reason="end_turn")
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        self.llamadas.append(kwargs)
        if self.error:
            raise self.error
        return self._respuesta


def fragmento(texto, documento, pagina, titulo=None):
    metadata = {"source": documento, "pagina": pagina}
    if titulo is not None:
        metadata["titulo"] = titulo
    return Document(page_content=texto, metadata=metadata)
