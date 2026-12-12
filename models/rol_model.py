import enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from connections import Base

if TYPE_CHECKING:  # solo para el editor; evita importaciones circulares al ejecutar
    from models.permiso_model import Permiso
    from models.usuario_model import Usuario


class NombreRol(str, enum.Enum):
    """Valores permitidos para el nombre del rol (como un enum en Sequelize)."""

    APRENDIZ = "Aprendiz"
    INSTRUCTOR = "Instructor"
    ADMINISTRADOR = "Administrador"

class Rol(Base):
    __tablename__ = "roles"

    rolID: Mapped[int] = mapped_column(
        "rolid",
        primary_key=True
    )

    # Solo acepta los valores de NombreRol.
    # native_enum=False: en PostgreSQL se guarda como texto + una regla CHECK,
    # así agregar un rol nuevo después es más sencillo que con un ENUM nativo.
    # values_callable: guarda el valor ("Aprendiz") y no el nombre (APRENDIZ).
    nombre: Mapped[NombreRol] = mapped_column(
        Enum(
            NombreRol,
            name="nombre_rol",
            native_enum=False,
            create_constraint=True,
            length=20,
            values_callable=lambda enum_cls: [e.value for e in enum_cls],
        ),
        unique=True,
        nullable=False
    )

    # true = activo, false = inactivo
    estado: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=true()
    )

    # Relación inversa: rol.usuarios devuelve la lista de usuarios con este rol.
    usuarios: Mapped[list["Usuario"]] = relationship(back_populates="rol")

    # rol.permisos -> lista de permisos del rol, a través de la tabla roles_permisos.
    # secondary="roles_permisos": nombre de la tabla intermedia (models/permiso_model.py).
    permisos: Mapped[list["Permiso"]] = relationship(
        secondary="roles_permisos", back_populates="roles"
    )
