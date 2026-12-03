from sqlalchemy import text
from sqlalchemy.orm import Session

from config import settings


def health_check(db: Session) -> dict:
    """Confirma que el servicio responde y que la base de datos está conectada."""
    db.execute(text("SELECT 1"))
    return {"servicio": settings.APP_NOMBRE, "estado": "ok", "baseDatos": "ok"}
