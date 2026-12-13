from ingesta import config
from collections import Counter

from app.busqueda import detectar_producto
from app.consulta import SIN_INFORMACION, recuperar, responder


def medir_recuperacion(db, preguntas: list[dict], k: int = 4,
                       umbral: float = config.UMBRAL_DISTANCIA, buscador=None) -> list[dict]:
    """Mide, sin llamar a Claude, si la búsqueda trae las fuentes correctas."""
    filas = []
    for p in preguntas:
        resultados = recuperar(db, p["pregunta"], k=k)    # vectores: de aquí salen las distancias
        ranking = buscador(p["pregunta"], k) if buscador else resultados
        # (documento, página) de cada fragmento recuperado, en orden de ranking
        recuperados = [(d.metadata["source"], d.metadata["pagina"]) for d, _ in ranking]
        distancias = [dist for _, dist in resultados]
        esperadas = [(f["documento"], f["pagina"]) for f in p["fuentes_esperadas"]]

        posiciones = {f"{doc} p{pag}": (recuperados.index((doc, pag)) + 1
                                       if (doc, pag) in recuperados else None)
                      for doc, pag in esperadas}
        pasan = sum(1 for dist in distancias if dist <= umbral)
        producto = detectar_producto(p["pregunta"])
        # intrusos: fragmentos recuperados de OTRO producto (solo si la pregunta nombra un modelo)
        intrusos = (sum(1 for d, _ in ranking if d.metadata.get("producto") not in (producto, "general"))
                    if producto else None)
        fila = {"id": p["id"], "tipo": p["tipo"], "reservada": p["reservada"],
                "posiciones": posiciones,
                "hit": all(pos is not None for pos in posiciones.values()),
                "mejor_distancia": round(min(distancias), 3),
                "pasan_umbral": pasan, "intrusos": intrusos}
        if p["abstencion"]:
            fila["cortada"] = pasan == 0   # True = el umbral evita llamar a Claude
        filas.append(fila)
    return filas


def resumir(filas: list[dict], reservadas: bool | None = False) -> dict:
    """Agrupa las filas en métricas: acierto de fuente y abstención, por separado."""
    if reservadas is not None:
        filas = [f for f in filas if f["reservada"] == reservadas]
    con = [f for f in filas if "cortada" not in f]
    sin = [f for f in filas if "cortada" in f]
    aciertos = sum(f["hit"] for f in con)
    cortadas = sum(f["cortada"] for f in sin)
    return {
        "con_respuesta": {"n": len(con), "hit": aciertos,
                          "tasa": round(aciertos / len(con), 2) if con else None},
        "sin_respuesta": {"n": len(sin), "cortadas": cortadas,
                          "tasa": round(cortadas / len(sin), 2) if sin else None},
        "fallos": [f["id"] for f in con if not f["hit"]] + [f["id"] for f in sin if not f["cortada"]],
    }


def medir_respuestas(db, cliente, chunks: list[dict], reranker, preguntas: list[dict],
                     repeticiones: int = 3, reservadas: bool | None = False) -> list[dict]:
    """Llama a responder() varias veces por pregunta y comprueba cada respuesta con reglas de código."""
    filas = []
    for p in preguntas:
        if reservadas is not None and p["reservada"] != reservadas:
            continue
        esperadas = {(f["documento"], f["pagina"]) for f in p["fuentes_esperadas"]}
        fallos, correctas, tokens, llamadas, primera = Counter(), 0, 0, 0, None
        for _ in range(repeticiones):
            r = responder(p["pregunta"], db, cliente, chunks, reranker)
            texto = r["respuesta"].casefold()
            citadas = {(c["documento"], c["pagina"]) for c in r["citas"]}
            se_abstuvo = SIN_INFORMACION.casefold() in texto
            if p["abstencion"]:
                reglas = {"abstencion": se_abstuvo, "sin_citas": not r["citas"]}
            else:
                reglas = {"datos": all(d.casefold() in texto for d in p["datos_esperados"]),
                          "fuentes": esperadas <= citadas,
                          "no_se_abstiene": not se_abstuvo,
                          "citas_validas": not r["invalidas"]}
            fallos.update(nombre for nombre, ok in reglas.items() if not ok)
            correctas += all(reglas.values())
            tokens += r["tokens"]["entrada"] + r["tokens"]["salida"]
            llamadas += r["stop_reason"] != "sin_llamada"
            primera = primera or r["respuesta"]
        filas.append({"id": p["id"], "tipo": p["tipo"], "reservada": p["reservada"],
                      "estabilidad": round(correctas / repeticiones, 2),
                      "fallos": dict(fallos), "llamadas": llamadas,
                      "tokens": tokens, "primera_respuesta": primera})
    return filas


def resumir_respuestas(filas: list[dict], preguntas: list[dict]) -> dict:
    """Resume una pasada real. Las preguntas con 'aceptado' se muestran pero no cuentan en la tasa."""
    aceptadas = {p["id"] for p in preguntas if "aceptado" in p}
    contadas = [f for f in filas if f["id"] not in aceptadas]
    perfectas = sum(f["estabilidad"] == 1.0 for f in contadas)
    return {"preguntas": len(contadas), "perfectas": perfectas,
            "tasa": round(perfectas / len(contadas), 2) if contadas else None,
            "fallos": [f["id"] for f in contadas if f["estabilidad"] < 1.0],
            "aceptados": [f["id"] for f in filas if f["id"] in aceptadas],
            "llamadas": sum(f["llamadas"] for f in filas),
            "tokens": sum(f["tokens"] for f in filas)}
