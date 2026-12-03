from sqlalchemy import select

from connections import SessionLocal
from models import NombreRol, Rol


def crear_roles_iniciales() -> None:
    """Inserta los roles del enum si todavía no existen (como un seeder de Sequelize).

    Se puede ejecutar muchas veces: solo crea los que falten.
    """
    with SessionLocal() as db:
        existentes = set(db.scalars(select(Rol.nombre)).all())
        for nombre in NombreRol:
            if nombre not in existentes:
                db.add(Rol(nombre=nombre, estado=True))
        db.commit()
