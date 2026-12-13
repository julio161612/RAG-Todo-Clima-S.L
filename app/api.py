import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app.consulta import abrir_indice, cargar_chunks, cargar_reranker, responder
from ingesta import config


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    load_dotenv(config.RAIZ / ".env")
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError("Falta ANTHROPIC_API_KEY. Escríbela en tu archivo .env")
    app.state.db = abrir_indice()                 # una sola vez
    app.state.cliente = anthropic.Anthropic()     # una sola vez
    app.state.chunks = cargar_chunks()            # una sola vez (texto para BM25)
    app.state.reranker = cargar_reranker()        # una sola vez (~2 s, 0,57 GB)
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
    return responder(entrada.pregunta, estado.db, estado.cliente, estado.chunks, estado.reranker)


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
