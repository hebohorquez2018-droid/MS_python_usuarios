from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from connections import Base

if TYPE_CHECKING:  # solo para el editor; evita importaciones circulares al ejecutar
    from models.rol_model import Rol


# Usuario: nombre de tu modelo.
# Base: clase base que proporciona SQLAlchemy para reconocer y registrar tus modelos
#
# Convención de nombres:
#   - En Python y en el JSON de la API: camelCase  (tipoDocumento)
#   - En la base de datos (PostgreSQL): snake_case  (tipo_documento)
# El primer argumento de mapped_column("...") es el nombre REAL de la columna en la tabla.
# Es lo mismo que hace Sequelize con:  tipoDocumento: { field: "tipo_documento" }
#
# El orden de los campos aquí es el mismo orden de las columnas en la tabla
# (create_all lo usa si algún día la tabla se crea desde cero).
class Usuario(Base):
    __tablename__ = "usuarios"
    # __table_args__ permite definir configuraciones adicionales para la tabla.
    #   Por ejemplo:
    #   - Restricciones de unicidad (UniqueConstraint).
    #   - Índices (Index).
    #   - Restricciones de validación (CheckConstraint).
    #   - Configuraciones específicas de la tabla.
    __table_args__ = (
        # Aquí van los nombres de las columnas en la BASE DE DATOS (snake_case).
        UniqueConstraint(
            "tipo_documento",
            "numero_documento",
            name="uq_usuarios_documento"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # Llave foránea: apunta a roles.rolid (como references en Sequelize).
    # nullable=True por los usuarios antiguos que no tienen rol.
    rolUsuarioID: Mapped[int | None] = mapped_column(
        "rolid",
        ForeignKey("roles.rolid", name="fk_usuarios_rol"),
        nullable=True
    )

    # Relación: usuario.rol devuelve el objeto Rol completo (como include en Sequelize).
    # No es una columna: no ocupa lugar en la tabla.
    rol: Mapped["Rol | None"] = relationship(back_populates="usuarios")

    cedulaDigital: Mapped[bool | None] = mapped_column(
        "cedula_digital",
        Boolean,
        nullable=True
    )

    # Tipo de documento
    tipoDocumento: Mapped[str | None] = mapped_column(
        "tipo_documento",
        String,
        nullable=True
    )

    # Número de documento
    numeroDocumento: Mapped[str | None] = mapped_column(
        "numero_documento",
        String,
        nullable=True
    )

    # Nombre de usuario
    nombreUsuario: Mapped[str] = mapped_column(
        "nombre_usuario",
        String,
        unique=True,
        nullable=False
    )

    # Correo electrónico
    email: Mapped[str | None] = mapped_column(
        String,
        unique=True,
        nullable=True
    )

    # Contraseña cifrada (hash)
    hashContrasena: Mapped[str] = mapped_column(
        "hash_contrasena",
        String,
        nullable=False
    )

    edad: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    genero: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    pais: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    departamento: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    ciudad: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    # --- Campos de control (al final) ---

    # Fecha de registro
    fechaRegistro: Mapped[datetime] = mapped_column(
        "fecha_registro",
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    # Cantidad de intentos fallidos
    intentosFallidos: Mapped[int] = mapped_column(
        "intentos_fallidos",
        Integer,
        nullable=False,
        default=0
    )

    # Fecha hasta la que estará bloqueado
    bloqueadoHasta: Mapped[datetime | None] = mapped_column(
        "bloqueado_hasta",
        DateTime,
        nullable=True
    )


#      Campo	                Configuración	                  Obligatorio
#      Nombre	         Mapped[str], nullable=False	              Sí
#      Email	         Mapped[str], nullable=False	              Sí
#     Teléfono	       Mapped[str \| None], nullable=True	          No
#  Tipo documento  	   Mapped[str \| None], nullable=True	          No
#      Edad	             Mapped[int], nullable=False	              Sí
