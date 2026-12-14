"""Pruebas de los límites de uso de la demo pública (app/limites.py). Sin modelos ni red."""
import pytest

from app.limites import ip_cliente, limitar_global_diario, limitar_por_cliente

MAXIMO, VENTANA = 3, 60      # valores pequeños para razonar con ellos; en la demo: 10 y 3600


# --- límite por visitante -----------------------------------------------------------------
def test_permite_hasta_el_maximo_y_luego_bloquea_diciendo_cuanto_esperar():
    registros = {}
    primeras = [limitar_por_cliente(registros, "1.1.1.1", t, MAXIMO, VENTANA) for t in (0, 10, 20)]
    assert primeras == [0, 0, 0]
    # La más antigua (t=0) caduca en 30 s; se redondea hacia arriba
    assert limitar_por_cliente(registros, "1.1.1.1", 30, MAXIMO, VENTANA) == 31


def test_la_ventana_se_desliza_y_libera_un_hueco_cuando_caduca_la_mas_antigua():
    registros = {}
    for t in (0, 10, 20):
        limitar_por_cliente(registros, "1.1.1.1", t, MAXIMO, VENTANA)
    assert limitar_por_cliente(registros, "1.1.1.1", 59, MAXIMO, VENTANA) == 2   # aún bloqueado
    assert limitar_por_cliente(registros, "1.1.1.1", 60, MAXIMO, VENTANA) == 0   # caducó la de t=0


def test_cada_visitante_tiene_su_propio_cupo():
    registros = {}
    for t in (0, 1, 2):
        limitar_por_cliente(registros, "1.1.1.1", t, MAXIMO, VENTANA)
    assert limitar_por_cliente(registros, "1.1.1.1", 3, MAXIMO, VENTANA) > 0     # el primero, agotado
    assert limitar_por_cliente(registros, "2.2.2.2", 3, MAXIMO, VENTANA) == 0    # otro, libre


def test_un_intento_rechazado_no_se_anota_asi_insistir_no_alarga_el_castigo():
    registros = {}
    for t in (0, 10, 20):
        limitar_por_cliente(registros, "1.1.1.1", t, MAXIMO, VENTANA)
    limitar_por_cliente(registros, "1.1.1.1", 30, MAXIMO, VENTANA)               # rechazado
    assert registros["1.1.1.1"] == [0, 10, 20]


# --- IP real del visitante -----------------------------------------------------------------
@pytest.mark.parametrize("cabecera, conexion, esperada", [
    ("203.0.113.7", "10.0.0.1", "203.0.113.7"),
    ("9.9.9.9, 203.0.113.7", "10.0.0.1", "203.0.113.7"),                 # una IP inventada delante no cuenta
    ("1.1.1.1, 2.2.2.2, 203.0.113.7", "10.0.0.1", "203.0.113.7"),
    (None, "127.0.0.1", "127.0.0.1"),                                    # sin cabecera: la conexión directa
    ("", "127.0.0.1", "127.0.0.1"),
    (" , ", "127.0.0.1", "127.0.0.1"),                                   # basura: la conexión directa
])
def test_ip_cliente_se_fia_solo_del_ultimo_valor_que_anade_el_proxy(cabecera, conexion, esperada):
    assert ip_cliente(cabecera, conexion) == esperada


# --- tope diario de llamadas a Claude ------------------------------------------------------
def test_el_tope_diario_se_agota_y_el_contador_no_pasa_del_maximo():
    estado = {}
    resultados = [limitar_global_diario(estado, "2026-12-14", MAXIMO) for _ in range(5)]
    assert resultados == [True, True, True, False, False]
    assert estado["usadas"] == MAXIMO


def test_el_tope_diario_se_reinicia_al_cambiar_de_dia():
    estado = {}
    for _ in range(MAXIMO):
        limitar_global_diario(estado, "2026-12-14", MAXIMO)
    assert limitar_global_diario(estado, "2026-12-14", MAXIMO) is False
    assert limitar_global_diario(estado, "2026-12-15", MAXIMO) is True
    assert estado == {"dia": "2026-12-15", "usadas": 1}
