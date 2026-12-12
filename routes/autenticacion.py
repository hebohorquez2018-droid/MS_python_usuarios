"""Autenticación con JWT.

- POST /usuarios/login: valida correo y contraseña y devuelve un token.
- verificar_token: dependencia que protege las demás rutas. Exige el header
      Authorization: Bearer <token>
  y, si el token es válido, entrega el usuario_id del usuario logueado.
- requiere_permiso: además del token, exige que el rol del usuario tenga el
  permiso de la ruta (tablas permisos y roles_permisos).
"""

from typing import Annotated

import jwt
from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import exists, select
from sqlalchemy.orm import selectinload

from connections import SesionBD
from controllers import usuario_controller
from helpers.constantes import EstadoUsuario, Permisos
from helpers.seguridad import decodificar_token
from models import Permiso, Usuario, roles_permisos
from schemas.respuesta_schema import RespuestaAPI
from schemas.respuestas_schema import TokenRespuesta
from schemas.usuario_schema import UsuarioLogin
from utils.errores import NoAutorizadoError, SinPermisosError

# HTTPBearer lee el header "Authorization: Bearer <token>" y además agrega el
# botón "Authorize" en /docs para probar con el token.
# auto_error=False: si falta el header no responde él con su propio error,
# sino que devuelve None y nosotros respondemos con el formato del proyecto (C01).
_esquema_bearer = HTTPBearer(auto_error=False)


async def verificar_token(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(_esquema_bearer)],
) -> int:
    """Valida el token y devuelve el usuario_id (como un middleware de auth en Express)."""
    if credenciales is None:
        raise NoAutorizadoError("Debes enviar el token en el header Authorization: Bearer <token>.")

    try:
        payload = decodificar_token(credenciales.credentials)
    except jwt.ExpiredSignatureError:
        raise NoAutorizadoError("El token ha expirado. Inicia sesión de nuevo.") from None
    except jwt.InvalidTokenError:
        raise NoAutorizadoError("El token no es válido.") from None

    return int(payload["sub"])


# Para usarlo en una ruta y obtener el id del usuario logueado:
#     async def mi_ruta(usuario_id: UsuarioAutenticado): ...
UsuarioAutenticado = Annotated[int, Depends(verificar_token)]


# ==============================================================================
# Permisos (tablas permisos y roles_permisos)
# ==============================================================================

def requiere_permiso(permiso: Permisos):
    """Crea una dependencia que solo deja pasar si el rol del usuario tiene ese permiso.

    Uso en una ruta:
        @router.post("/lista_usuarios", dependencies=[Depends(requiere_permiso(Permisos.USUARIOS_LISTAR))])

    Qué roles pueden usar el endpoint NO se escribe aquí: se define en la tabla
    roles_permisos. Para que otro rol lo use, basta con asignarle el permiso en la BD,
    sin cambiar código. Un permiso puede estar asignado a varios roles.

    Cada petición consulta la BD, así un cambio de rol o de permisos aplica de
    inmediato, aunque el token del usuario todavía no haya vencido.
    """

    async def verificar_permiso(usuario_id: UsuarioAutenticado, db: SesionBD) -> Usuario:
        usuario = await db.scalar(
            select(Usuario)
            .options(selectinload(Usuario.rol))
            .where(Usuario.usuario_id == usuario_id)
        )
        # El token es válido pero el usuario fue eliminado después del login.
        if usuario is None:
            raise NoAutorizadoError("El usuario del token ya no existe. Inicia sesión de nuevo.")
        if usuario.estado_usuario == EstadoUsuario.INACTIVO:
            raise SinPermisosError("Tu usuario está inactivo.")
        if not usuario.rol.estado:
            raise SinPermisosError("Tu rol está inactivo.")

        # ¿Existe la pareja (rol del usuario, permiso activo) en roles_permisos?
        # exists() solo pregunta "¿hay al menos una fila?", sin traer datos.
        tiene_permiso = await db.scalar(
            select(
                exists().where(
                    roles_permisos.c.rol_id == usuario.rol_id,
                    roles_permisos.c.permiso_id == Permiso.permiso_id,
                    Permiso.codigo == permiso,
                    Permiso.estado.is_(True),
                )
            )
        )
        if not tiene_permiso:
            raise SinPermisosError("No tienes permisos para realizar esta acción.")
        return usuario

    return verificar_permiso


# ==============================================================================
# Rutas públicas (no piden token)
# ==============================================================================

router = APIRouter(prefix="/usuarios", tags=["Autenticación"])


@router.post("/login", response_model=RespuestaAPI[TokenRespuesta])
async def iniciar_sesion(datos: UsuarioLogin, db: SesionBD):
    return await usuario_controller.iniciar_sesion(datos, db)
