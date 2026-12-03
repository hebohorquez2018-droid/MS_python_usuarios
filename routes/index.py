from fastapi import FastAPI

from routes import health_routes, usuario_routes


def registrar_rutas(app: FastAPI) -> None:
    """Punto único donde se montan todas las rutas (como app.use en Express)."""
    app.include_router(usuario_routes.router)
    app.include_router(health_routes.router)
