"""Permisos por rol (RBAC: control de acceso basado en roles).

Cada PERMISO representa una acción, normalmente un endpoint (ej: "usuarios.listar").
La tabla intermedia roles_permisos dice qué roles tienen cada permiso, así:
  - un rol puede tener muchos permisos
  - un permiso (endpoint) puede tenerlo más de un rol

    roles                roles_permisos             permisos
    ┌────────────────┐   ┌───────────────────┐      ┌──────────────────────────┐
    │ 3 Administrador│◄──│ rol_id=3, perm=1  │─────►│ 1 usuarios.crear         │
    │ 2 Instructor   │◄──│ rol_id=3, perm=2  │──┬──►│ 2 usuarios.listar        │
    │ 1 Aprendiz     │   │ rol_id=2, perm=2  │──┘   │ ...                      │
    └────────────────┘   └───────────────────┘      └──────────────────────────┘

Es lo mismo que un belongsToMany de Sequelize con { through: "roles_permisos" }.
"""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Column, ForeignKey, String, Table, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from connections import Base

if TYPE_CHECKING:  # solo para el editor; evita importaciones circulares al ejecutar
    from models.rol_model import Rol


# Tabla intermedia: solo guarda parejas (rol, permiso). No necesita una clase propia.
# La llave primaria es la pareja completa: el mismo permiso no se repite para un rol.
# ondelete="CASCADE": si se borra un rol o un permiso, sus asignaciones se borran solas.
roles_permisos = Table(
    "roles_permisos",
    Base.metadata,
    Column("rol_id", ForeignKey("roles.rolid", ondelete="CASCADE"), primary_key=True),
    Column("permiso_id", ForeignKey("permisos.permiso_id", ondelete="CASCADE"), primary_key=True),
)


class Permiso(Base):
    __tablename__ = "permisos"

    permiso_id: Mapped[int] = mapped_column(primary_key=True)

    # Identificador de la acción que usan las rutas, ej: "usuarios.listar".
    # Los valores salen del enum Permisos (helpers/constantes.py).
    codigo: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    # Texto para personas: qué permite hacer este permiso.
    descripcion: Mapped[str | None] = mapped_column(String(255))

    # false = permiso desactivado: NINGÚN rol puede usar ese endpoint
    # (sirve para apagar una acción sin borrar sus asignaciones).
    estado: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )

    # permiso.roles -> lista de roles que tienen este permiso.
    roles: Mapped[list["Rol"]] = relationship(
        secondary=roles_permisos, back_populates="permisos"
    )
