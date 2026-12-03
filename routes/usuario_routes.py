from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from connections import get_db
from controllers import usuario_controller
from schemas.usuario_schema import UsuarioCrear, UsuarioLogin, UsuarioRespuesta

router = APIRouter(prefix="/api/usuarios", tags=["Usuarios"])


@router.post("/", response_model=UsuarioRespuesta, status_code=status.HTTP_201_CREATED)
def crear_usuario(datos: UsuarioCrear, db: Session = Depends(get_db)):
    return usuario_controller.crear_usuario(datos, db)


@router.get("/", response_model=list[UsuarioRespuesta])
def listar_usuarios(db: Session = Depends(get_db)):
    return usuario_controller.listar_usuarios(db)


@router.post("/login", response_model=UsuarioRespuesta)
def iniciar_sesion(datos: UsuarioLogin, db: Session = Depends(get_db)):
    return usuario_controller.iniciar_sesion(datos, db)
