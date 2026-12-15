from types import SimpleNamespace

import anthropic
import httpx
import pytest
from fastapi.testclient import TestClient

import app.consulta as consulta
from app.api import app
from dobles import FalsoCliente, FalsoReranker, fragmento


@pytest.fixture
def api(monkeypatch):
    """La API sin su arranque pesado (no se usa `with`): el estado se rellena con dobles de prueba."""
    cliente = FalsoCliente()
    valores = {"db": None, "chunks": [], "cliente": cliente, "reranker": FalsoReranker([5.0]),
               "registros_visitantes": {}, "limite_visitante": (1000, 3600),
               "limite_diario": {}, "max_llamadas_dia": 100}
    for nombre, valor in valores.items():
        monkeypatch.setattr(app.state, nombre, valor, raising=False)
    candidato = (fragmento("El código E-12 indica sensor averiado", "manual_ac200.pdf", 2,
                           "Manual del AC-200"), 0.1)
    monkeypatch.setattr(consulta, "recuperar_candidatos", lambda db, chunks, pregunta: [candidato])
    return SimpleNamespace(http=TestClient(app), cliente=cliente, estado=app.state)


def preguntar(api, texto="¿Qué es E-12?", ip=None):
    cabeceras = {"X-Forwarded-For": ip} if ip else {}
    return api.http.post("/preguntar", json={"pregunta": texto}, headers=cabeceras)


# --- /health y validación de la entrada ---------------------------------------------------------

def test_health_responde_que_el_servicio_esta_vivo(api):
    respuesta = api.http.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}


@pytest.mark.parametrize("cuerpo", [
    {"pregunta": ""},
    {"pregunta": "     "},
    {"pregunta": "a" * 501},
    {},
])
def test_preguntar_rechaza_entradas_no_validas_con_422(api, cuerpo):
    assert api.http.post("/preguntar", json=cuerpo).status_code == 422


# --- respuesta normal ---------------------------------------------------------------------------

def test_preguntar_con_evidencia_devuelve_respuesta_citas_y_tokens(api):
    respuesta = preguntar(api)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["respuesta"] == "El sensor está averiado [1]."
    assert cuerpo["citas"] == [{"n": 1, "documento": "manual_ac200.pdf",
                                "titulo": "Manual del AC-200", "pagina": 2}]
    assert cuerpo["invalidas"] == []
    assert cuerpo["tokens"] == {"entrada": 1823, "salida": 137}
    assert cuerpo["stop_reason"] == "end_turn"


def test_preguntar_acepta_exactamente_500_caracteres(api):
    assert preguntar(api, texto="a" * 500).status_code == 200


# --- límite por visitante -----------------------------------------------------------------------

def test_la_tercera_pregunta_del_mismo_visitante_recibe_429_con_retry_after(api):
    api.estado.limite_visitante = (2, 3600)
    codigos = [preguntar(api, ip="1.1.1.1").status_code for _ in range(2)]
    tercera = preguntar(api, ip="1.1.1.1")
    assert codigos == [200, 200]
    assert tercera.status_code == 429
    assert int(tercera.headers["retry-after"]) > 0
    assert len(api.cliente.llamadas) == 2          # la rechazada no llegó a Claude


def test_una_ip_falsa_al_principio_de_x_forwarded_for_no_esquiva_el_limite(api):
    api.estado.limite_visitante = (2, 3600)
    # Cloud Run añade la IP real AL FINAL (9.9.9.9); el visitante solo controla lo de delante.
    codigos = [preguntar(api, ip=f"10.0.0.{i}, 9.9.9.9").status_code for i in range(1, 4)]
    assert codigos == [200, 200, 429]


def test_otro_visitante_no_se_ve_afectado_por_el_limite_de_uno(api):
    api.estado.limite_visitante = (1, 3600)
    assert preguntar(api, ip="1.1.1.1").status_code == 200
    assert preguntar(api, ip="1.1.1.1").status_code == 429
    assert preguntar(api, ip="2.2.2.2").status_code == 200


# --- tope diario --------------------------------------------------------------------------------

def test_con_el_tope_diario_agotado_responde_200_con_aviso_y_sin_llamar_a_claude(api):
    api.estado.max_llamadas_dia = 1
    primera = preguntar(api, ip="1.1.1.1").json()
    segunda = preguntar(api, ip="2.2.2.2")
    assert primera["stop_reason"] == "end_turn"
    assert segunda.status_code == 200
    assert segunda.json()["stop_reason"] == "limite_diario"
    assert segunda.json()["respuesta"] == consulta.LIMITE_DIARIO
    assert len(api.cliente.llamadas) == 1


def test_las_preguntas_fuera_de_tema_no_consumen_el_tope_diario(api):
    api.estado.max_llamadas_dia = 1
    api.estado.reranker = FalsoReranker([-9.0])          # ningún fragmento pasa el umbral
    for i in range(1, 4):
        assert preguntar(api, ip=f"3.3.3.{i}").json()["stop_reason"] == "sin_llamada"
    api.estado.reranker = FalsoReranker([5.0])           # ahora sí hay evidencia
    assert preguntar(api, ip="4.4.4.4").json()["stop_reason"] == "end_turn"


# --- errores del proveedor ----------------------------------------------------------------------

_PETICION = httpx.Request("POST", "https://api.anthropic.com/v1/messages")


def _respuesta(codigo):
    return httpx.Response(codigo, request=_PETICION)


@pytest.mark.parametrize("error, estado_esperado", [
    (anthropic.AuthenticationError("clave sk-ant-SECRETA", response=_respuesta(401), body=None), 500),
    (anthropic.RateLimitError("limite SECRETO", response=_respuesta(429), body=None), 503),
    (anthropic.APIConnectionError(message="conexion SECRETA", request=_PETICION), 503),
    (anthropic.APIStatusError("interno SECRETO", response=_respuesta(500), body=None), 502),
])
def test_un_fallo_de_anthropic_se_traduce_en_un_mensaje_amable_sin_filtrar_detalles(
        api, error, estado_esperado):
    api.cliente.error = error
    respuesta = preguntar(api)
    assert respuesta.status_code == estado_esperado
    assert "detail" in respuesta.json()
    assert "SECRET" not in respuesta.text
