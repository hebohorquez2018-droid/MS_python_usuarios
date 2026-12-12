from fastapi import FastAPI

from routes import autenticacion, health_routes, usuario_routes


def registrar_rutas(app: FastAPI) -> None:
    """Punto único donde se montan todas las rutas (como app.use en Express)."""
    app.include_router(autenticacion.router)  # login (público)
    app.include_router(usuario_routes.router)  # protegidas con token
    app.include_router(health_routes.router)
