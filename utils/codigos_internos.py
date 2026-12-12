from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

# Códigos internos de respuesta (equivalente a exports.internalCodes en Node).
# Toda respuesta de la API, exitosa o con error, sale con esta estructura:
#   { statusCode, message, internalCode, success, data?, errors? }
CODIGOS_INTERNOS: dict[str, dict[str, Any]] = {
    # ---------- Éxito ----------
    # Proceso ejecutado exitosamente
    "E00": {
        "statusCode": 200,
        "message": "OK",
        "internalCode": "E00",
        "success": True,
    },
    # Recurso creado exitosamente
    "E01": {
        "statusCode": 201,
        "message": "Recurso creado",
        "internalCode": "E01",
        "success": True,
    },
    # Consulta realizada (si no hay resultados, data = [])
    "E03": {
        "statusCode": 200,
        "message": "Consulta realizada",
        "internalCode": "E03",
        "success": True,
        "data": [],
    },
    # Recurso actualizado exitosamente
    "E04": {
        "statusCode": 200,
        "message": "Modificación realizada",
        "internalCode": "E04",
        "success": True,
    },

    # ---------- Cliente ----------
    # Proceso ejecutado exitosamente pero no se cumple el objetivo
    # (datos inválidos, duplicados, rol inexistente, cuenta bloqueada...)
    "C00": {
        "statusCode": 200,
        "message": "Operación realizada con novedades",
        "internalCode": "C00",
        "success": False,
    },
    # Usuario no tiene token o tiene token inválido/vencido/manipulado
    # (también se usa para credenciales incorrectas en el login)
    "C01": {
        "statusCode": 401,
        "message": "Usuario no autenticado",
        "internalCode": "C01",
        "success": False,
    },
    # Usuario no cuenta con permisos suficientes
    "C03": {
        "statusCode": 403,
        "message": "Usuario no autorizado",
        "internalCode": "C03",
        "success": False,
    },
    # Recurso no encontrado, cuando se busca un atributo por ID
    "C04": {
        "statusCode": 200,
        "message": "Recurso no encontrado",
        "internalCode": "C04",
        "success": True,
    },

    # ---------- Servidor ----------
    # Excepción de parte del servidor /catch
    "S00": {
        "statusCode": 500,
        "message": "Error inesperado",
        "internalCode": "S00",
        "success": False,
    },
    # Excepción al consumir servicios externos
    "S02": {
        "statusCode": 502,
        "message": "Error inesperado",
        "internalCode": "S02",
        "success": False,
    },
    # Excepción de parte de base de datos
    "S03": {
        "statusCode": 503,
        "message": "Error inesperado",
        "internalCode": "S03",
        "success": False,
    },
    # Excepción al consumir otro Microservicio
    "S04": {
        "statusCode": 502,
        "message": "Error inesperado",
        "internalCode": "S04",
        "success": False,
    },
}

# Marca para saber si se pasó "data" o no (data=None es un valor válido).
_SIN_DATA = object()


def respuesta(
    codigo: str,
    message: str | None = None,
    data: Any = _SIN_DATA,
    errors: list | None = None,
) -> JSONResponse:
    """Arma la respuesta HTTP a partir de un código interno.

    Ejemplos:
        respuesta("E01", data=usuario)                          -> 201, Recurso creado
        respuesta("C00", "Ese correo ya está registrado.")      -> 200, success false
    """
    contenido = dict(CODIGOS_INTERNOS[codigo])  # copia, para no modificar la tabla
    if message:
        contenido["message"] = message
    if data is not _SIN_DATA:
        contenido["data"] = data
    if errors:
        contenido["errors"] = errors

    # jsonable_encoder convierte modelos Pydantic, fechas, etc. a JSON.
    return JSONResponse(
        status_code=contenido["statusCode"],
        content=jsonable_encoder(contenido),
    )
