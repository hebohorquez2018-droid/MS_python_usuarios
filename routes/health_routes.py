from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from connections import get_db
from controllers import health_controller

router = APIRouter(prefix="/api/usuarios/healthCheck", tags=["Health"])


@router.get("/")
def health_check(db: Session = Depends(get_db)):
    return health_controller.health_check(db)
