from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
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

class Usuario(Base):
    __tablename__ = "usuarios"
    # __table_args__ permite definir configuraciones adicionales para la tabla.
    #   Por ejemplo:
    #   - Restricciones de unicidad (UniqueConstraint).
    #   - Índices (Index).
    #   - Restricciones de validación (CheckConstraint).
    #   - Configuraciones específicas de la tabla.
    __table_args__ = (
        # No puede haber dos usuarios con el mismo tipo + número de documento.
        # (Sí se permite el mismo número con distinto tipo: CC 123 y TI 123.)
        # Aquí van los nombres de las columnas en la BASE DE DATOS.
        # El name debe coincidir con la regla que ya existe en PostgreSQL.
        UniqueConstraint(
            "tipo_documento",
            "numero_documento",
            name="uq_usuarios_documento"
        ),
    )

    # ID del usuario
    usuario_id: Mapped[int] = mapped_column(
        primary_key=True
    )

    # ID del centro
    centro_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )
    # ID del rol del usuario
    rol_id: Mapped[int] = mapped_column(
        ForeignKey("roles.rolid", name="fk_usuarios_rol"),
        nullable=False
    )

    # Relación: usuario.rol devuelve el objeto Rol completo (no es una columna).
    # Rol tiene back_populates="rol", así que este atributo es obligatorio.
    rol: Mapped["Rol"] = relationship(back_populates="usuarios")

    cedula_digital: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True
    )

    # Tipo de documento (obligatorio)
    tipo_documento: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    # Número de documento (obligatorio)
    numero_documento: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    # Nombre de usuario
    nombres_usuario: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    # Apellidos de usuario
    apellidos_usuario: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    # edad
    edad: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    # Fecha de nacimiento
    fecha_nacimiento: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    # genero
    genero: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    # Correo electrónico
    email: Mapped[str | None] = mapped_column(
        String,
        unique=True,
        nullable=True
    )

    # numero de telefono
    numero_telefono: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    # Nombre del pais
    pais: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    # Nombre de departamento
    departamento: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    # Nombre de ciudad
    ciudad: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    # Estado de usuario
    estado_usuario: Mapped[str | None] = mapped_column(
        String,
        nullable=True,
        default="Activo"
    )

    # Contraseña cifrada (hash)
    hashContrasena: Mapped[str] = mapped_column(
        "hash_contrasena",
        String,
        nullable=False
    )

    # Cantidad de intentos fallidos
    intentos_fallidos: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    # Fecha hasta la que estará bloqueado
    tiempo_bloqueado: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    # Fecha creacion de usuario
    fecha_creacion: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        server_default=func.now()
    )

    # Fecha de actualizacion del usuario
    fecha_actualizacion: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        onupdate=func.now()
    )


#      Campo	                Configuración	                  Obligatorio
#      Nombre	         Mapped[str], nullable=False	              Sí
#      Email	         Mapped[str], nullable=False	              Sí
#     Teléfono	       Mapped[str \| None], nullable=True	          No
#  Tipo documento  	   Mapped[str \| None], nullable=True	          No
#      Edad	             Mapped[int], nullable=False	              Sí
#      str             →          tipo texto.
#    str | None        →       texto o ausencia de valor.
#  nullable=False      →        no permite NULL en la BD.
#  nullable=True       →         permite NULL en la BD.
#  None en Pydantic    →    el campo es opcional en la petición.
