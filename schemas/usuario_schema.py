import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from models.rol_model import NombreRol


class UsuarioCrear(BaseModel):
    """Lo que debe llegar en el body del POST."""

    # Los que tienen "= None" / default=None son opcionales; el resto, obligatorios.

    # Si no se envía, el controller asigna el rol "Aprendiz".
    rolUsuarioID: int | None = Field(default=None, gt=0)
    cedulaDigital: bool | None = None
    tipoDocumento: str = Field(min_length=1, max_length=5)  # CC, TI, CE, PA, NIT...
    numeroDocumento: str = Field(min_length=3, max_length=20)
    nombreUsuario: str = Field(min_length=3, max_length=50)
    # EmailStr valida el formato del correo (usa la librería email-validator).
    email: EmailStr = Field(max_length=100)
    contrasena: str = Field(min_length=8)
    edad: int | None = Field(default=None, ge=0, le=120)  # ge = >=, le = <=
    genero: str | None = Field(default=None, max_length=30)
    pais: str | None = Field(default=None, max_length=100)
    departamento: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)

    @field_validator("tipoDocumento")
    @classmethod
    def normalizar_tipo_documento(cls, valor: str) -> str:
        # "cc", " Cc " y "CC" se guardan igual.
        return valor.strip().upper()

    @field_validator("numeroDocumento")
    @classmethod
    def validar_numero_documento(cls, valor: str) -> str:
        valor = valor.strip().upper()
        # Solo letras y números (los pasaportes pueden llevar letras).
        if not re.fullmatch(r"[A-Z0-9]+", valor):
            raise ValueError("El número de documento solo puede tener letras y números.")
        return valor

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, valor: str) -> str:
        # Se guarda en minúsculas para que "Ana@Correo.com" y "ana@correo.com"
        # cuenten como el mismo correo.
        return valor.lower()

    @field_validator("nombreUsuario")
    @classmethod
    def limpiar_nombre(cls, valor: str) -> str:
        valor = valor.strip()
        if len(valor) < 3:
            raise ValueError("El nombre de usuario debe tener al menos 3 caracteres.")
        return valor

    @field_validator("genero", "pais", "departamento", "ciudad")
    @classmethod
    def limpiar_texto_opcional(cls, valor: str | None) -> str | None:
        # Quita espacios; si queda vacío ("" o "   ") se guarda como null.
        if valor is None:
            return None
        valor = valor.strip()
        return valor or None

    @field_validator("contrasena")
    @classmethod
    def validar_contrasena(cls, valor: str) -> str:
        if not re.search(r"[A-Z]", valor):
            raise ValueError("Debe incluir al menos una mayúscula.")
        if not re.search(r"[a-z]", valor):
            raise ValueError("Debe incluir al menos una minúscula.")
        if not re.search(r"\d", valor):
            raise ValueError("Debe incluir al menos un número.")
        return valor


class UsuarioLogin(BaseModel):
    """Body del POST /login. Aquí no se valida la fortaleza de la contraseña: solo se compara."""

    nombreUsuario: str = Field(min_length=1)
    contrasena: str = Field(min_length=1)

    @field_validator("nombreUsuario")
    @classmethod
    def limpiar_nombre(cls, valor: str) -> str:
        return valor.strip()


class RolRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rolID: int
    nombre: NombreRol
    estado: bool


class UsuarioRespuesta(BaseModel):
    """Lo que devuelve la API (nunca incluye la contraseña)."""

    model_config = ConfigDict(from_attributes=True)

    # El JSON de respuesta sale en este mismo orden.
    id: int
    rolUsuarioID: int | None
    rol: RolRespuesta | None  # el rol completo, anidado
    cedulaDigital: bool | None
    tipoDocumento: str | None
    numeroDocumento: str | None
    nombreUsuario: str
    email: str | None
    edad: int | None
    genero: str | None
    pais: str | None
    departamento: str | None
    ciudad: str | None
    fechaRegistro: datetime
