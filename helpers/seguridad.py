from datetime import UTC, datetime, timedelta

import bcrypt
import jwt
from starlette.concurrency import run_in_threadpool

from config import settings

# bcrypt es lento A PROPÓSITO (~0.2 s por hash) para dificultar ataques de fuerza bruta.
# Ese cálculo usa CPU, no espera a la red, así que un "await" normal no lo libera:
# si se llamara directo dentro de un "async def", congelaría el servidor mientras calcula.
# run_in_threadpool lo ejecuta en otro hilo y el servidor sigue atendiendo peticiones.


def _hashear(contrasena: str) -> str:
    return bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verificar(contrasena: str, hash_guardado: str) -> bool:
    return bcrypt.checkpw(contrasena.encode("utf-8"), hash_guardado.encode("utf-8"))


async def hashear_contrasena(contrasena: str) -> str:
    return await run_in_threadpool(_hashear, contrasena)


async def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    return await run_in_threadpool(_verificar, contrasena, hash_guardado)


# ==============================================================================
# JWT (JSON Web Token)
# ==============================================================================
# Un JWT tiene 3 partes separadas por puntos: encabezado.datos.firma
# Los datos (payload) NO están cifrados, cualquiera puede leerlos: nunca guardar
# contraseñas ahí. La FIRMA, hecha con JWT_SECRET, impide modificarlos: si alguien
# cambia el usuario_id, la firma deja de coincidir y el token se rechaza.


def crear_token(usuario) -> str:
    ahora = datetime.now(UTC)
    payload = {
        "sub": str(usuario.usuario_id),
        "usuario_id": usuario.usuario_id,
        "email": usuario.email,
        "rol_id": usuario.rol_id,
        "iat": ahora,
        "exp": ahora + timedelta(minutes=settings.JWT_MINUTOS_EXPIRACION),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITMO)


def decodificar_token(token: str) -> dict:
    """Valida firma y vencimiento, y devuelve los datos (como jwt.verify en Node).

    Lanza jwt.ExpiredSignatureError si ya venció, o jwt.InvalidTokenError si
    es falso, está mal formado o fue modificado.
    """
    return jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALGORITMO],  # solo se acepta este algoritmo
        options={"require": ["exp", "sub"]},  # sin vencimiento o sin dueño -> inválido
    )
