import pytest
from langchain_core.documents import Document

from app.busqueda import (buscar_bm25, detectar_producto, filtrar_por_puntuacion,
                          fusionar_rrf, reordenar)
from ingesta import config


def _doc(id_chunk: str) -> Document:
    """Fragmento inventado: solo importa su chunk_id."""
    return Document(page_content=f"texto {id_chunk}", metadata={"chunk_id": id_chunk})


@pytest.mark.parametrize("pregunta, esperado", [
    ("¿Qué significa E-12 en el AC-200?", "AC-200"),
    ("garantía del ac300", "AC-300"),
    ("manual del AC 200", "AC-200"),
    ("diferencias entre AC-200 y AC-300", None),
    ("¿Cuántas vacaciones tengo?", None),
    ("el AC-200 y otra vez el AC-200", "AC-200"),
    ("AC-2000", None),
    ("MAC-200", None),
])
def test_detectar_producto(pregunta, esperado):
    assert detectar_producto(pregunta) == esperado


def test_rrf_gana_el_que_aparece_en_los_dos_rankings():
    d1, d2, d3 = _doc("d1"), _doc("d2"), _doc("d3")
    vectores = [(d1, 0.2), (d2, 0.4)]
    bm25 = [(d2, 9.0), (d3, 5.0)]
    resultado = fusionar_rrf([vectores, bm25])
    assert [d.metadata["chunk_id"] for d, _ in resultado] == ["d2", "d1", "d3"]
    assert resultado[0][1] == pytest.approx(1 / 62 + 1 / 61)


def test_rrf_sin_rankings_devuelve_vacio():
    assert fusionar_rrf([]) == []
    assert fusionar_rrf([[], []]) == []


def test_rrf_respeta_k():
    ranking = [(_doc(f"d{i}"), 1.0) for i in range(1, 6)]
    assert len(fusionar_rrf([ranking], k=2)) == 2


def test_rrf_no_duplica_un_fragmento_repetido():
    d1 = _doc("d1")
    resultado = fusionar_rrf([[(d1, 0.1)], [(d1, 7.0)]])
    assert len(resultado) == 1


def _chunk(id_chunk, texto, producto, vigente=True):
    return {"texto": texto,
            "metadata": {"chunk_id": id_chunk, "producto": producto, "vigente": vigente}}


CHUNKS = [
    _chunk("c1", "El código E-12 indica sensor de temperatura averiado", "AC-200"),
    _chunk("c2", "La garantía del termostato dura dos años", "general"),
    _chunk("c3", "Manual de instalación del AC-300 con pantalla", "AC-300"),
    _chunk("c4", "Código E-12 antiguo obsoleto sensor", "AC-200", vigente=False),
    _chunk("c5", "Horario de atención al cliente de lunes a viernes", "general"),
]


def _ids(resultado):
    return [doc.metadata["chunk_id"] for doc, _ in resultado]


def test_bm25_encuentra_el_codigo_exacto():
    resultado = buscar_bm25(CHUNKS, "¿Qué significa E-12?")
    assert _ids(resultado)[0] == "c1"


def test_bm25_ignora_fragmentos_no_vigentes():
    assert "c4" not in _ids(buscar_bm25(CHUNKS, "código E-12 sensor"))


def test_bm25_con_producto_excluye_los_de_otro_modelo():
    assert _ids(buscar_bm25(CHUNKS, "manual instalación")) == ["c3"]
    assert buscar_bm25(CHUNKS, "manual instalación", producto="AC-200") == []


def test_bm25_no_devuelve_fragmentos_sin_coincidencias():
    assert buscar_bm25(CHUNKS, "xyzzy") == []


def test_bm25_ignora_los_acentos():
    assert _ids(buscar_bm25(CHUNKS, "garantia"))[0] == "c2"


class FalsoReranker:
    """Doble de prueba: devuelve las puntuaciones que le damos y apunta con qué lo llamaron."""

    def __init__(self, puntos):
        self.puntos = puntos
        self.llamadas = []

    def rerank(self, pregunta, textos):
        self.llamadas.append((pregunta, textos))
        return (p for p in self.puntos)  # generador, como el modelo real


def test_reordenar_ordena_por_la_puntuacion_del_reranker():
    d1, d2, d3 = _doc("d1"), _doc("d2"), _doc("d3")
    candidatos = [(d1, 0.9), (d2, 0.5), (d3, 0.1)]
    resultado = reordenar(FalsoReranker([-5.0, 3.0, -1.0]), "pregunta", candidatos)
    assert _ids(resultado) == ["d2", "d3", "d1"]
    assert [p for _, p in resultado] == [3.0, -1.0, -5.0]


def test_reordenar_respeta_k():
    candidatos = [(_doc(f"d{i}"), 0.0) for i in range(1, 4)]
    resultado = reordenar(FalsoReranker([1.0, 3.0, 2.0]), "pregunta", candidatos, k=2)
    assert _ids(resultado) == ["d2", "d3"]


def test_reordenar_sin_candidatos_no_llama_al_reranker():
    reranker = FalsoReranker([])
    assert reordenar(reranker, "pregunta", []) == []
    assert reranker.llamadas == []


def test_reordenar_pasa_pregunta_y_textos_en_orden():
    candidatos = [(_doc("d1"), 0.0), (_doc("d2"), 0.0)]
    reranker = FalsoReranker([1.0, 2.0])
    reordenar(reranker, "¿Qué es E-12?", candidatos)
    assert reranker.llamadas == [("¿Qué es E-12?", ["texto d1", "texto d2"])]


def test_filtrar_se_queda_con_los_que_superan_el_umbral_y_mantiene_el_orden():
    reordenados = [(_doc("d1"), 2.0), (_doc("d2"), -1.0), (_doc("d3"), 0.5)]
    resultado = filtrar_por_puntuacion(reordenados, umbral=0.0)
    assert _ids(resultado) == ["d1", "d3"]


def test_filtrar_conserva_el_que_esta_justo_en_el_umbral():
    resultado = filtrar_por_puntuacion([(_doc("d1"), -4.0)], umbral=-4.0)
    assert _ids(resultado) == ["d1"]


def test_filtrar_sin_ninguno_que_llegue_devuelve_vacio():
    reordenados = [(_doc("d1"), -9.0), (_doc("d2"), -7.5)]
    assert filtrar_por_puntuacion(reordenados, umbral=-4.0) == []


def test_filtrar_usa_por_defecto_el_umbral_del_proyecto():
    u = config.UMBRAL_RERANKER
    reordenados = [(_doc("debajo"), u - 0.1), (_doc("justo"), u), (_doc("encima"), u + 0.1)]
    assert _ids(filtrar_por_puntuacion(reordenados)) == ["justo", "encima"]
