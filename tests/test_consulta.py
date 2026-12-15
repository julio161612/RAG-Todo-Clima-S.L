from types import SimpleNamespace

from langchain_core.documents import Document

import app.consulta as consulta
from app.consulta import construir_contexto, resolver_citas
from ingesta import config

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


class FalsoReranker:
    """Devuelve la puntuación que le damos a cada fragmento."""

    def __init__(self, puntos):
        self.puntos = puntos

    def rerank(self, pregunta, textos):
        return (p for p in self.puntos)


class FalsoCliente:
    """Imita a anthropic.Anthropic: apunta con qué lo llamaron y devuelve una respuesta fija."""

    def __init__(self, texto="El sensor está averiado [1].", entrada=1823, salida=137):
        self.llamadas = []
        self._respuesta = SimpleNamespace(
            content=[SimpleNamespace(type="text", text=texto)],
            usage=SimpleNamespace(input_tokens=entrada, output_tokens=salida),
            stop_reason="end_turn")
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        self.llamadas.append(kwargs)
        return self._respuesta


def _con_un_candidato(monkeypatch):
    candidato = (_fragmento("El código E-12 indica sensor averiado", "manual_ac200.pdf", 2,
                            "Manual del AC-200"), 0.1)
    monkeypatch.setattr(consulta, "recuperar_candidatos", lambda db, chunks, pregunta: [candidato])


def test_preguntar_sin_evidencia_no_llama_a_claude(monkeypatch):
    _con_un_candidato(monkeypatch)
    cliente = FalsoCliente()
    salida = consulta.preguntar("¿Capital de Francia?", None, cliente, [], FalsoReranker([-9.0]))
    assert salida["respuesta"] == consulta.SIN_INFORMACION
    assert salida["stop_reason"] == "sin_llamada"
    assert salida["fuentes"] == {}
    assert salida["tokens"] == {"entrada": 0, "salida": 0}
    assert cliente.llamadas == []


def test_preguntar_sin_evidencia_no_gasta_cupo_diario(monkeypatch):
    _con_un_candidato(monkeypatch)
    consultas_de_cupo = []
    consulta.preguntar("¿Capital de Francia?", None, FalsoCliente(), [], FalsoReranker([-9.0]),
                       permiso_llamada=lambda: consultas_de_cupo.append(1) or True)
    assert consultas_de_cupo == []


def test_preguntar_con_el_tope_diario_agotado_no_llama_a_claude(monkeypatch):
    _con_un_candidato(monkeypatch)
    cliente = FalsoCliente()
    salida = consulta.preguntar("¿Qué es E-12?", None, cliente, [], FalsoReranker([5.0]),
                                permiso_llamada=lambda: False)
    assert salida["respuesta"] == consulta.LIMITE_DIARIO
    assert salida["stop_reason"] == "limite_diario"
    assert cliente.llamadas == []


def test_preguntar_con_evidencia_llama_una_vez_a_claude_con_los_fragmentos(monkeypatch):
    _con_un_candidato(monkeypatch)
    cliente = FalsoCliente()
    salida = consulta.preguntar("¿Qué es E-12?", None, cliente, [], FalsoReranker([5.0]),
                                permiso_llamada=lambda: True)
    assert salida["respuesta"] == "El sensor está averiado [1]."
    assert salida["tokens"] == {"entrada": 1823, "salida": 137}
    assert salida["stop_reason"] == "end_turn"
    assert salida["fuentes"][1]["documento"] == "manual_ac200.pdf"
    assert len(cliente.llamadas) == 1
    llamada = cliente.llamadas[0]
    assert llamada["model"] == config.MODELO_LLM
    assert llamada["system"] == consulta.SYSTEM_PROMPT
    contenido = llamada["messages"][0]["content"]
    assert '<fragmento n="1">' in contenido and "E-12 indica sensor averiado" in contenido
    assert "Pregunta: ¿Qué es E-12?" in contenido
