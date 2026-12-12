from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from utils.codigos_internos import respuesta


async def health_check(db: AsyncSession) -> JSONResponse:
    """Confirma que el servicio responde y que la base de datos está conectada.

    Si la base de datos no responde, el middleware devuelve S03.
    """
    await db.execute(text("SELECT 1"))
    return respuesta(
        "E00",
        data={"servicio": settings.APP_NOMBRE, "estado": "ok", "baseDatos": "ok"},
    )
