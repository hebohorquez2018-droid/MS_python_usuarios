from typing import Annotated

from fastapi import APIRouter, Depends, status

from connections import SesionBD
from controllers import usuario_controller
from helpers.constantes import Permisos
from models import Usuario
from routes.autenticacion import requiere_permiso
from schemas.respuesta_schema import RespuestaAPI
from schemas.respuestas_schema import (
    CamposFront,
    EstadoActualizado,
    UsuarioActualizado,
    UsuarioCamposEspecificos,
    UsuarioRespuesta,
)
from schemas.usuario_schema import (
    UsuarioActualizar,
    UsuarioCambiarEstado,
    UsuarioCrear,
    UsuarioPorId,
)

# Cada ruta declara su permiso con dependencies=[Depends(requiere_permiso(...))]:
#   1. exige un token válido (Authorization: Bearer <token>)    -> si no, C01 (401)
#   2. exige que el rol del usuario tenga ese permiso          -> si no, C03 (403)
# Qué roles tienen cada permiso se define en la tabla roles_permisos.
# El login está en routes/autenticacion.py porque ese sí es público.
router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

# Creacion de usuario
@router.post(
    "/crear_usuario",
    response_model=RespuestaAPI[UsuarioRespuesta],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(requiere_permiso(Permisos.USUARIOS_CREAR))],
)
async def crear_usuario(datos: UsuarioCrear, db: SesionBD):
    return await usuario_controller.crear_usuario(datos, db)

# Listar todos los usuarios full data
@router.post(
    "/lista_usuarios",
    response_model=RespuestaAPI[list[UsuarioRespuesta]],
    dependencies=[Depends(requiere_permiso(Permisos.USUARIOS_LISTAR))],
)
async def listar_usuarios(db: SesionBD):
    return await usuario_controller.listar_usuarios(db)

# Listar todos los usuarios con data especifica
@router.post(
    "/lista_usuarios_campos_especificos",
    response_model=RespuestaAPI[list[UsuarioCamposEspecificos]],
    dependencies=[Depends(requiere_permiso(Permisos.USUARIOS_LISTAR_CAMPOS_ESPECIFICOS))],
)
async def lista_usuarios_campos_especificos(db: SesionBD):
    return await usuario_controller.lista_usuarios_campos_especificos(db)

# Obtener un usuario por su ID
@router.post(
    "/obtener_usuario_por_id",
    response_model=RespuestaAPI[CamposFront],
    dependencies=[Depends(requiere_permiso(Permisos.USUARIOS_OBTENER_POR_ID))],
)
async def obtener_usuario_por_id(datos: UsuarioPorId, db: SesionBD):
    return await usuario_controller.obtener_usuario_por_id(datos, db)

# Actualizar un usuario por su ID
@router.post(
    "/actualizar_usuario",
    response_model=RespuestaAPI[UsuarioActualizado],
    dependencies=[Depends(requiere_permiso(Permisos.USUARIOS_ACTUALIZAR))],
)
async def actualizar_usuario(datos: UsuarioActualizar, db: SesionBD):
    return await usuario_controller.actualizar_usuario(datos, db)

# Cambiar el estado de un usuario (Activo / Inactivo)
# Aquí el permiso se pide como parámetro (no en dependencies=[...]) porque se
# necesita el usuario logueado: requiere_permiso lo devuelve después de validarlo.
@router.post("/cambiar_estado_usuario", response_model=RespuestaAPI[EstadoActualizado])
async def cambiar_estado_usuario(
    datos: UsuarioCambiarEstado,
    db: SesionBD,
    usuario_logueado: Annotated[Usuario, Depends(requiere_permiso(Permisos.USUARIOS_CAMBIAR_ESTADO))],
):
    return await usuario_controller.cambiar_estado_usuario(datos, usuario_logueado.usuario_id, db)
