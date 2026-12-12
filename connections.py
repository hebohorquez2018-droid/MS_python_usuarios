from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from config import settings

# asyncpg: driver asíncrono de PostgreSQL (como "pg" en Node, pero con async/await).
DATABASE_URL = URL.create(
    "postgresql+asyncpg",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=int(settings.DB_PORT) if settings.DB_PORT else None,
    database=settings.DB_NAME,
)

# Pool de conexiones: se reutilizan entre peticiones en vez de abrir una nueva cada vez.
#   pool_size     -> conexiones abiertas de forma permanente.
#   max_overflow  -> conexiones extra que se abren en picos de carga y luego se cierran.
#   pool_pre_ping -> antes de usar una conexión verifica que siga viva (evita errores
#                    si PostgreSQL se reinició o cerró conexiones inactivas).
engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

# expire_on_commit=False: después del commit los objetos conservan sus datos.
# En async es necesario: si se "vencieran", leer usuario.email haría una consulta
# oculta sin await, y eso en modo asíncrono lanza error (MissingGreenlet).
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)


class Base(DeclarativeBase):
    """Clase base de la que heredan todos los modelos."""


async def get_db() -> AsyncGenerator[AsyncSession]:
    """Abre una sesión por petición y la cierra al terminar (async with = try/finally)."""
    async with SessionLocal() as db:
        yield db


# Tipo listo para usar en las rutas:  async def ruta(db: SesionBD): ...
# FastAPI ve el Depends y entrega una sesión nueva en cada petición.
SesionBD = Annotated[AsyncSession, Depends(get_db)]
