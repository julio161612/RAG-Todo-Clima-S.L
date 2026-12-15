"""CPU realmente disponible para este programa (importa dentro de contenedores)."""
import math
import os
from pathlib import Path

RUTA_CPU_MAX = Path("/sys/fs/cgroup/cpu.max")    # límite de CPU que impone el contenedor (cgroup v2)


def hilos_disponibles(ruta_cpu_max: Path = RUTA_CPU_MAX) -> int:
    """Cuántos hilos conviene usar: la cuota de CPU del contenedor, no los núcleos de la máquina.

    Un contenedor de 2 vCPU en una máquina de 10 núcleos ve os.cpu_count() == 10. Si ONNX crea 10 hilos,
    se estorban en 2 CPU y el reranker tarda ~4 veces más. Con la variable HILOS_CPU se puede forzar a mano."""
    forzado = os.getenv("HILOS_CPU")
    if forzado and forzado.isdigit() and int(forzado) > 0:
        return int(forzado)
    try:
        cuota, periodo = ruta_cpu_max.read_text().split()    # p. ej. "200000 100000" = 2 CPU; "max 100000" = sin límite
        if cuota != "max":
            return max(1, math.ceil(int(cuota) / int(periodo)))
    except (OSError, ValueError):                            # no existe el archivo (Windows, cgroup v1...) o formato raro
        pass
    return os.cpu_count() or 1
