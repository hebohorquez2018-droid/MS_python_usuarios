from fastapi import APIRouter

from connections import SesionBD
from controllers import health_controller

router = APIRouter(prefix="/api/usuarios/healthCheck", tags=["Health"])


@router.get("/")
async def health_check(db: SesionBD):
    return await health_controller.health_check(db)
