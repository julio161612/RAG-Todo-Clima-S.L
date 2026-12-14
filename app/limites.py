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
