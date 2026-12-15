import os

from comun.cpu import hilos_disponibles


def _cpu_max(tmp_path, texto):
    ruta = tmp_path / "cpu.max"
    ruta.write_text(texto)
    return ruta


def test_cuota_de_dos_cpu(tmp_path, monkeypatch):
    monkeypatch.delenv("HILOS_CPU", raising=False)
    assert hilos_disponibles(_cpu_max(tmp_path, "200000 100000\n")) == 2


def test_cuota_fraccionaria_se_redondea_hacia_arriba(tmp_path, monkeypatch):
    monkeypatch.delenv("HILOS_CPU", raising=False)
    assert hilos_disponibles(_cpu_max(tmp_path, "150000 100000\n")) == 2
    assert hilos_disponibles(_cpu_max(tmp_path, "50000 100000\n")) == 1


def test_sin_limite_usa_los_nucleos_de_la_maquina(tmp_path, monkeypatch):
    monkeypatch.delenv("HILOS_CPU", raising=False)
    assert hilos_disponibles(_cpu_max(tmp_path, "max 100000\n")) == (os.cpu_count() or 1)


def test_archivo_inexistente_o_roto_no_falla(tmp_path, monkeypatch):
    monkeypatch.delenv("HILOS_CPU", raising=False)
    esperado = os.cpu_count() or 1
    assert hilos_disponibles(tmp_path / "no_existe") == esperado
    assert hilos_disponibles(_cpu_max(tmp_path, "basura")) == esperado


def test_la_variable_fuerza_el_valor(tmp_path, monkeypatch):
    monkeypatch.setenv("HILOS_CPU", "3")
    assert hilos_disponibles(_cpu_max(tmp_path, "200000 100000\n")) == 3


def test_variable_invalida_se_ignora(tmp_path, monkeypatch):
    monkeypatch.setenv("HILOS_CPU", "abc")
    assert hilos_disponibles(_cpu_max(tmp_path, "200000 100000\n")) == 2


def test_variable_cero_se_ignora(tmp_path, monkeypatch):
    monkeypatch.setenv("HILOS_CPU", "0")        # 0 hilos no tiene sentido: se usa la cuota del contenedor
    assert hilos_disponibles(_cpu_max(tmp_path, "200000 100000\n")) == 2
