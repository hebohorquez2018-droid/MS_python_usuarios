class AppError(Exception):
    """Error de negocio con su código interno (ver utils/codigos_internos.py).

    El middleware lo convierte en JSON con el formato estándar.
    """

    codigo_interno = "C00"

    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


class NoAutorizadoError(AppError):
    """Credenciales incorrectas o token inválido -> 401."""

    codigo_interno = "C01"


class SinPermisosError(AppError):
    """El usuario está autenticado pero no tiene permisos -> 403."""

    codigo_interno = "C03"


class NoEncontradoError(AppError):
    """Un dato necesario para la operación no existe (ej: el rol indicado)."""

    codigo_interno = "C00"


class ConflictoError(AppError):
    """Duplicados o estados que impiden la operación (correo ya registrado, rol inactivo...)."""

    codigo_interno = "C00"


class BloqueadoError(AppError):
    """Cuenta bloqueada temporalmente por intentos fallidos."""

    codigo_interno = "C00"
