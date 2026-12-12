import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from utils.codigos_internos import respuesta
from utils.errores import AppError

logger = logging.getLogger(__name__)


# Traducción de los mensajes de Pydantic según el tipo de error.
# {min_length}, {ge}, etc. se reemplazan con los valores definidos en el schema (Field(...)).
MENSAJES_VALIDACION = {
    "missing": "Campo obligatorio.",
    "string_type": "Debe ser un texto.",
    "string_too_short": "Debe tener al menos {min_length} caracteres.",
    "string_too_long": "No puede tener más de {max_length} caracteres.",
    "int_type": "Debe ser un número entero.",
    "int_parsing": "Debe ser un número entero.",
    "int_from_float": "Debe ser un número entero, sin decimales.",
    "greater_than": "Debe ser mayor que {gt}.",
    "greater_than_equal": "Debe ser mayor o igual a {ge}.",
    "less_than": "Debe ser menor que {lt}.",
    "less_than_equal": "Debe ser menor o igual a {le}.",
    "bool_type": "Debe ser true o false.",
    "bool_parsing": "Debe ser true o false.",
    "date_type": "Debe ser una fecha con formato AAAA-MM-DD.",
    "date_parsing": "Debe ser una fecha con formato AAAA-MM-DD.",
    "date_from_datetime_parsing": "Debe ser una fecha con formato AAAA-MM-DD.",
    "date_from_datetime_inexact": "Debe ser solo la fecha (AAAA-MM-DD), sin hora.",
    "json_invalid": "El JSON enviado no es válido. Revisa comas, comillas y llaves.",
    "model_attributes_type": "El body debe ser un objeto JSON.",
    "extra_forbidden": "Este campo no se puede enviar en esta petición.",
    "dict_type": "El body debe ser un objeto JSON.",
}


def traducir_error(error: dict) -> dict:
    """Convierte un error de Pydantic en {"campo": ..., "mensaje": ...} en español."""
    # loc = ("body", "email") -> campo = "email"
    # loc = ("path", "usuario_id") -> campo = "usuario_id"  (parámetro de la URL)
    # loc = ("query", "rol_id") -> campo = "rol_id"  (parámetro ?rol_id=...)
    campo = ".".join(
        str(parte) for parte in error["loc"] if parte not in ("body", "path", "query")
    ) or "body"
    tipo = error["type"]

    if tipo == "missing" and campo == "body":
        mensaje = "Debes enviar un body en formato JSON."
    elif tipo == "json_invalid":
        # Ahí loc trae la posición del error dentro del JSON, no un campo.
        campo = "body"
        mensaje = MENSAJES_VALIDACION[tipo]
    elif tipo == "value_error":
        if campo == "email":
            # El único value_error de email viene de EmailStr (formato inválido).
            mensaje = "El correo no tiene un formato válido."
        else:
            # Mensajes de nuestros @field_validator, que ya están en español.
            mensaje = error["msg"].removeprefix("Value error, ")
    elif tipo == "enum":
        # Valor que no está en el enum (helpers/constantes.py).
        # ctx["expected"] = "'CC', 'TI' or 'CE'" -> se traduce el "or".
        opciones = error.get("ctx", {}).get("expected", "").replace(" or ", " o ")
        mensaje = f"Valor no permitido. Debe ser uno de: {opciones}."
    elif tipo in MENSAJES_VALIDACION:
        mensaje = MENSAJES_VALIDACION[tipo].format(**error.get("ctx", {}))
    else:
        # Tipo no traducido todavía: se deja el mensaje original de Pydantic.
        mensaje = error["msg"]

    return {"campo": campo, "mensaje": mensaje}


def registrar_manejo_errores(app: FastAPI) -> None:
    """Equivalente al middleware de errores (err, req, res, next) de Express."""

    # Errores de negocio: raise ConflictoError(...), NoAutorizadoError(...), etc.
    # Cada clase de utils/errores.py trae su código interno (C00, C01, C03...).
    @app.exception_handler(AppError)
    async def manejar_app_error(request: Request, exc: AppError):
        return respuesta(exc.codigo_interno, exc.mensaje)

    # Body inválido (falta un campo, formato incorrecto...) -> C00 con la lista de errores.
    @app.exception_handler(RequestValidationError)
    async def manejar_validacion(request: Request, exc: RequestValidationError):
        errores = [traducir_error(error) for error in exc.errors()]
        return respuesta("C00", "Los datos enviados no son válidos.", errors=errores)

    # Errores HTTP de FastAPI: ruta que no existe (404), método no permitido (405)... -> C00
    @app.exception_handler(StarletteHTTPException)
    async def manejar_http(request: Request, exc: StarletteHTTPException):
        mensajes_http = {
            404: "La ruta solicitada no existe.",
            405: "Método HTTP no permitido para esta ruta.",
        }
        return respuesta("C00", mensajes_http.get(exc.status_code, str(exc.detail)))

    # Falla de la base de datos (caída, consulta inválida...) -> S03, sin mostrar detalles.
    @app.exception_handler(SQLAlchemyError)
    async def manejar_error_bd(request: Request, exc: SQLAlchemyError):
        logger.exception("Error de base de datos en %s %s", request.method, request.url.path)
        return respuesta("S03")

    # Cualquier otro error no previsto -> S00, sin mostrar detalles internos.
    @app.exception_handler(Exception)
    async def manejar_error_inesperado(request: Request, exc: Exception):
        logger.exception("Error no controlado en %s %s", request.method, request.url.path)
        return respuesta("S00")
