import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

import models  # noqa: F401  (registra todos los modelos antes de create_all)
from config import settings
from connections import Base, engine
from helpers.semillas import (
    crear_administrador_inicial,
    crear_permisos_iniciales,
    crear_roles_iniciales,
    crear_vista_roles_permisos,
)
from middlewares.manejo_errores import registrar_manejo_errores
from routes.index import registrar_rutas

# Logger de uvicorn: los mensajes salen con su mismo formato ("INFO:     ...").
logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Se ejecuta una vez al arrancar el servidor, no cada vez que se importa este archivo.

    # Prueba la conexión antes de todo: si falla, el servidor no arranca.
    try:
        async with engine.connect() as conexion:
            await conexion.execute(text("SELECT 1"))
    except Exception as error:
        logger.error(f"Error al conectar a la base de datos '{settings.DB_NAME}': {error}")
        raise
    logger.info("Base de datos conectada correctamente")

    # create_all es síncrono por dentro: run_sync lo ejecuta sobre la conexión asíncrona.
    async with engine.begin() as conexion:
        await conexion.run_sync(Base.metadata.create_all)  # crea las tablas que falten (como sequelize.sync())
    await crear_roles_iniciales()                          # Aprendiz, Instructor y Administrador
    await crear_permisos_iniciales()                       # permisos de los endpoints y sus roles
    await crear_vista_roles_permisos()                     # vista con nombres: qué rol tiene qué permiso
    await crear_administrador_inicial()                    # admin del .env, si no hay ninguno

    logger.info(f"Microservicio corriendo en el puerto {settings.PORT}")
    yield

    # Al apagar el servidor: cierra todas las conexiones del pool.
    await engine.dispose()


app = FastAPI(title=settings.APP_NOMBRE, lifespan=lifespan)

registrar_manejo_errores(app)
registrar_rutas(app)


# Equivalente a app.listen(PORT) en Express.
# Solo se ejecuta cuando corres "python app.py", no cuando otro archivo importa este.
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host=settings.HOST, port=settings.PORT, reload=True)
