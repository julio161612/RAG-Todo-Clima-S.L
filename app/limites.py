"""Límites de uso de la demo pública. El estado vive en memoria: se reinicia si la instancia se reinicia."""


def limitar_por_cliente(registros: dict[str, list[float]], cliente: str, ahora: float,
                        maximo: int, ventana: float) -> int:
    """Ventana deslizante por cliente. Devuelve 0 si puede preguntar (y lo anota), o los segundos de espera."""
    recientes = [t for t in registros.get(cliente, []) if ahora - t < ventana]
    if len(recientes) >= maximo:
        registros[cliente] = recientes
        return int(ventana - (ahora - recientes[0])) + 1      # cuando caduque la pregunta más antigua
    recientes.append(ahora)
    registros[cliente] = recientes
    return 0


def ip_cliente(x_forwarded_for: str | None, ip_conexion: str) -> str:
    """IP del visitante. Detrás de Cloud Run, Google AÑADE al final de X-Forwarded-For la IP real:
    ese último valor no lo puede falsificar el cliente (el primero sí)."""
    entradas = [e.strip() for e in (x_forwarded_for or "").split(",") if e.strip()]
    return entradas[-1] if entradas else ip_conexion


def limitar_global_diario(estado: dict, hoy: str, maximo: int) -> bool:
    """Tope de llamadas a Claude por día para toda la demo. True = queda cupo (y lo consume)."""
    if estado.get("dia") != hoy:                 # día nuevo: el contador vuelve a cero
        estado["dia"], estado["usadas"] = hoy, 0
    if estado["usadas"] >= maximo:
        return False
    estado["usadas"] += 1
    return True
