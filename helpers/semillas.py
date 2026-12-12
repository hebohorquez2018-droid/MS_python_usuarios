from sqlalchemy import select, text
from sqlalchemy.orm import selectinload

from connections import SessionLocal
from helpers.constantes import PERMISOS_INICIALES
from models import NombreRol, Permiso, Rol


async def crear_roles_iniciales() -> None:
    """Inserta los roles del enum si todavía no existen (como un seeder de Sequelize).

    Se puede ejecutar muchas veces: solo crea los que falten.
    """
    async with SessionLocal() as db:
        existentes = set((await db.scalars(select(Rol.nombre))).all())
        for nombre in NombreRol:
            if nombre not in existentes:
                db.add(Rol(nombre=nombre, estado=True))
        await db.commit()


async def crear_permisos_iniciales() -> None:
    """Crea los permisos de PERMISOS_INICIALES que todavía no existan en la BD.

    Solo cuando un permiso se crea por primera vez se asigna a sus roles iniciales.
    Si ya existía, no se toca: así se respetan los cambios que hagas a mano en
    roles_permisos (por ejemplo, darle "usuarios.listar" al Instructor).
    Debe ejecutarse después de crear_roles_iniciales().
    """
    async with SessionLocal() as db:
        existentes = set((await db.scalars(select(Permiso.codigo))).all())
        # Clave = texto del rol ("Administrador"). selectinload(Rol.permisos) deja
        # cargada la lista de permisos de cada rol: al asignar permiso.roles,
        # SQLAlchemy también la actualiza, y en async no puede cargarla "a demanda".
        roles = {
            rol.nombre.value: rol
            for rol in (await db.scalars(select(Rol).options(selectinload(Rol.permisos)))).all()
        }
        for codigo, config in PERMISOS_INICIALES.items():
            if codigo in existentes:
                continue
            permiso = Permiso(codigo=codigo, descripcion=config["descripcion"], estado=True)
            permiso.roles = [roles[nombre] for nombre in config["roles"]]
            db.add(permiso)
        await db.commit()


# Vista: una "consulta guardada" en la BD que se usa como si fuera una tabla.
# roles_permisos solo guarda ids (rol_id=3, permiso_id=2); la vista los une con
# roles y permisos para leerlo con nombres:
#     SELECT * FROM vista_roles_permisos;
#     rol           | permiso         | descripcion          | permiso_activo | rol_activo
#     Administrador | usuarios.listar | Listar usuarios ...  | true           | true
# No guarda datos propios: siempre muestra lo que hay en las tablas en ese momento.
# Para asignar o quitar permisos se sigue usando la tabla roles_permisos.
_SQL_VISTA_ROLES_PERMISOS = """
CREATE OR REPLACE VIEW vista_roles_permisos AS
SELECT
    r.nombre       AS rol,
    p.codigo       AS permiso,
    p.descripcion  AS descripcion,
    p.estado       AS permiso_activo,
    r.estado       AS rol_activo,
    r.rolid        AS rol_id,
    p.permiso_id   AS permiso_id
FROM roles_permisos rp
JOIN roles r    ON r.rolid = rp.rol_id
JOIN permisos p ON p.permiso_id = rp.permiso_id
ORDER BY p.codigo, r.nombre
"""


async def crear_vista_roles_permisos() -> None:
    """Crea (o actualiza) la vista vista_roles_permisos. Se puede ejecutar muchas veces."""
    async with SessionLocal() as db:
        await db.execute(text(_SQL_VISTA_ROLES_PERMISOS))
        await db.commit()
