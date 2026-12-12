from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class RespuestaAPI(BaseModel, Generic[T]):
    """Estructura estándar de respuesta (ver utils/codigos_internos.py).

    Solo se usa para documentar en /docs qué devuelve cada endpoint:
    RespuestaAPI[UsuarioRespuesta] = respuesta con un usuario dentro de "data".
    """

    statusCode: int
    message: str
    internalCode: str
    success: bool
    data: T | None = None
