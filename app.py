from contextlib import asynccontextmanager

from fastapi import FastAPI

import models  # noqa: F401  (registra todos los modelos antes de create_all)
from config import settings
from connections import Base, engine
from helpers.semillas import crear_roles_iniciales
from middlewares.manejo_errores import registrar_manejo_errores
from routes.index import registrar_rutas


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Se ejecuta una vez al arrancar el servidor, no cada vez que se importa este archivo.
    Base.metadata.create_all(bind=engine)  # crea las tablas que falten (como sequelize.sync())
    crear_roles_iniciales()                # Aprendiz, Instructor y Administrador
    yield


app = FastAPI(title=settings.APP_NOMBRE, lifespan=lifespan)

registrar_manejo_errores(app)
registrar_rutas(app)


# Equivalente a app.listen(PORT) en Express.
# Solo se ejecuta cuando corres "python app.py", no cuando otro archivo importa este.
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host=settings.HOST, port=settings.PORT, reload=True)
