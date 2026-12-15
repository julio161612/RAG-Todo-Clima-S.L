from langchain_core.documents import Document

from app.consulta import construir_contexto, resolver_citas

FUENTES = {
    1: {"documento": "manual_ac200.pdf", "titulo": "Manual del termostato AC-200", "pagina": 2},
    2: {"documento": "faq_atencion_cliente.pdf", "titulo": "FAQ de atención al cliente", "pagina": 3},
}


def test_resolver_citas_una_cita_valida_trae_documento_y_pagina():
    citas, invalidas = resolver_citas("El sensor está averiado [1].", FUENTES)
    assert citas == [{"n": 1, **FUENTES[1]}]
    assert invalidas == []


def test_resolver_citas_repetidas_salen_una_vez_y_ordenadas():
    # Se usan el 8 y el 1 a propósito: en un conjunto de Python el 8 se recorre antes que el 1,
    # así que sin `sorted` el resultado saldría [8, 1] y el test fallaría.
    fuentes = {1: FUENTES[1], 8: FUENTES[2]}
    citas, _ = resolver_citas("Primero [8]. Luego [1][8][1].", fuentes)
    assert [c["n"] for c in citas] == [1, 8]


def test_resolver_citas_una_inexistente_va_a_invalidas_y_no_a_citas():
    citas, invalidas = resolver_citas("Está averiado [1] y además [5].", FUENTES)
    assert [c["n"] for c in citas] == [1]
    assert invalidas == [5]


def test_resolver_citas_sin_citas_devuelve_dos_listas_vacias():
    assert resolver_citas("No tengo información sobre eso.", FUENTES) == ([], [])


def _fragmento(texto, documento, pagina, titulo=None):
    metadata = {"source": documento, "pagina": pagina}
    if titulo is not None:   # sin título, la clave no existe (como puede pasar con un fragmento real)
        metadata["titulo"] = titulo
    return Document(page_content=texto, metadata=metadata)


DOS_RESULTADOS = [
    (_fragmento("Texto A", "manual_ac200.pdf", 2, "Manual del AC-200"), 0.1),
    (_fragmento("Texto B", "faq_atencion_cliente.pdf", 3), 0.2),
]


def test_construir_contexto_numera_desde_uno():
    _, fuentes = construir_contexto(DOS_RESULTADOS)
    assert list(fuentes) == [1, 2]


def test_construir_contexto_etiqueta_cada_fragmento_con_su_numero():
    texto, _ = construir_contexto(DOS_RESULTADOS)
    assert texto == ('<fragmento n="1">\nTexto A\n</fragmento>\n\n'
                     '<fragmento n="2">\nTexto B\n</fragmento>')


def test_construir_contexto_las_fuentes_apuntan_al_fragmento_correcto():
    _, fuentes = construir_contexto(DOS_RESULTADOS)
    assert fuentes[1] == {"documento": "manual_ac200.pdf", "titulo": "Manual del AC-200", "pagina": 2}
    assert fuentes[2] == {"documento": "faq_atencion_cliente.pdf", "titulo": None, "pagina": 3}


def test_construir_contexto_sin_resultados_devuelve_vacio():
    assert construir_contexto([]) == ("", {})
