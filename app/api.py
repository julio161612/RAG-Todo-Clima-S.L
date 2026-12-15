import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app.consulta import abrir_indice, cargar_chunks, cargar_reranker, responder
from app.limites import ip_cliente, limitar_global_diario, limitar_por_cliente
from ingesta import config


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    load_dotenv(config.RAIZ / ".env")
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError("Falta ANTHROPIC_API_KEY. Escríbela en tu archivo .env")
    with ThreadPoolExecutor(max_workers=3) as pool:   # lo pesado es leer disco: así se lee a la vez
        pendiente_db = pool.submit(abrir_indice)      # índice + modelo de embeddings
        pendiente_chunks = pool.submit(cargar_chunks)     # texto para BM25
        pendiente_reranker = pool.submit(cargar_reranker)     # 0,57 GB
        app.state.db = pendiente_db.result()          # una sola vez cada uno
        app.state.chunks = pendiente_chunks.result()
        app.state.reranker = pendiente_reranker.result()
    app.state.cliente = anthropic.Anthropic()     # una sola vez
    app.state.db.similarity_search("calentamiento", k=1)           # primera inferencia de cada modelo
    list(app.state.reranker.rerank("calentamiento", ["calentamiento"]))   # (así la 1.ª pregunta real no la paga)
    app.state.registros_visitantes = {}           # IP -> instantes de sus preguntas recientes
    app.state.limite_visitante = (config.LIMITE_PREGUNTAS_VISITANTE, config.VENTANA_VISITANTE_S)
    app.state.limite_diario = {}                  # {"dia": ..., "usadas": ...}
    app.state.max_llamadas_dia = config.LIMITE_LLAMADAS_DIA
    yield


app = FastAPI(title="Asistente Todo Clima S.L.", lifespan=ciclo_de_vida)


class PreguntaIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    pregunta: str = Field(min_length=1, max_length=500)


class Cita(BaseModel):
    n: int
    documento: str
    titulo: str | None = None
    pagina: int


class Tokens(BaseModel):
    entrada: int
    salida: int


class RespuestaOut(BaseModel):
    respuesta: str
    citas: list[Cita]
    invalidas: list[int]
    tokens: Tokens
    stop_reason: str


@app.post("/preguntar", response_model=RespuestaOut)
def endpoint_preguntar(entrada: PreguntaIn, request: Request):
    estado = request.app.state
    visitante = ip_cliente(request.headers.get("x-forwarded-for"),
                           request.client.host if request.client else "desconocida")
    espera = limitar_por_cliente(estado.registros_visitantes, visitante, time.monotonic(),
                                 *estado.limite_visitante)
    if espera:
        raise HTTPException(status_code=429, headers={"Retry-After": str(espera)},
                            detail=f"Demasiadas preguntas. Vuelve a intentarlo en {espera} segundos.")
    hoy = datetime.now(timezone.utc).date().isoformat()
    def queda_cupo() -> bool:        # se consulta justo antes de llamar a Claude
        return limitar_global_diario(estado.limite_diario, hoy, estado.max_llamadas_dia)
    return responder(entrada.pregunta, estado.db, estado.cliente, estado.chunks, estado.reranker,
                     permiso_llamada=queda_cupo)


@app.get("/health")
def estado_servicio():
    """Respuesta si el servicio está vivo. El lifespan ya cargó todo antes de aceptar tráfico."""
    return {"estado": "ok"}


PAGINA = Path(__file__).parent / "static" / "index.html"


@app.get("/", include_in_schema=False)
def pagina_chat():
    return FileResponse(PAGINA)


log = logging.getLogger("todoclima.api")

ERRORES_ANTHROPIC = [
    # (clase del SDK, código HTTP, mensaje al usuario, descripción para el log)
    (anthropic.AuthenticationError, 500, "Servicio no disponible.",
     "Clave de Anthropic incorrecta (401)"),
    (anthropic.RateLimitError, 503, "El servicio está ocupado. Inténtalo en un momento.",
     "Límite de peticiones de Anthropic (429)"),
    (anthropic.APIConnectionError, 503, "El servicio está ocupado. Inténtalo en un momento.",
     "Sin conexión con Anthropic"),
    (anthropic.APIStatusError, 502, "Servicio no disponible.",
     "Error de la API de Anthropic"),
]


def registrar_errores(app: FastAPI) -> None:
    for clase, estado, mensaje, descripcion in ERRORES_ANTHROPIC:
        def manejador(request, exc, estado=estado, mensaje=mensaje, descripcion=descripcion):
            log.error("%s: %s", descripcion, exc)
            return JSONResponse(status_code=estado, content={"detail": mensaje})
        app.add_exception_handler(clase, manejador)


registrar_errores(app)
