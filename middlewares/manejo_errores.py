import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from utils.errores import AppError

logger = logging.getLogger(__name__)


def registrar_manejo_errores(app: FastAPI) -> None:
    """Equivalente al middleware de errores (err, req, res, next) de Express."""

    @app.exception_handler(AppError)
    async def manejar_app_error(request: Request, exc: AppError):
        return JSONResponse(status_code=exc.status_code, content={"mensaje": exc.mensaje})

    @app.exception_handler(Exception)
    async def manejar_error_inesperado(request: Request, exc: Exception):
        logger.exception("Error no controlado en %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"mensaje": "Error interno del servidor."})
