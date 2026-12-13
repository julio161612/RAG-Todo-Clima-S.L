"""Lectura de archivos del índice. Solo usa la librería estándar: la ingesta y la API lo comparten."""
import json
from pathlib import Path


def leer_json(ruta: Path, defecto):
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else defecto


def leer_chunks(ruta: Path) -> list[dict]:
    if not ruta.exists():
        return []
    return [json.loads(l) for l in ruta.read_text(encoding="utf-8").splitlines() if l.strip()]
