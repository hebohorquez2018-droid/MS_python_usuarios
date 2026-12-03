class AppError(Exception):
    """Error de negocio con su código HTTP. El middleware lo convierte en JSON."""

    status_code = 400

    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


class NoAutorizadoError(AppError):
    status_code = 401


class NoEncontradoError(AppError):
    status_code = 404


class ConflictoError(AppError):
    status_code = 409


class BloqueadoError(AppError):
    status_code = 423
