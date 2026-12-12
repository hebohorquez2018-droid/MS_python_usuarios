"""Schemas de PETICIONES: los datos que cada ruta recibe en el body.

Aquí se valida lo que llega del cliente (tipos, largos, formatos) antes de
llegar al controlador. Las respuestas están en respuestas_schema.py.

Las expresiones regulares están en helpers/expresiones_regulares.py y los
valores permitidos (enums) en helpers/constantes.py.
"""

from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from helpers.constantes import EstadoUsuario, Genero, TipoDocumento
from helpers.expresiones_regulares import (
    NUMERO_DOCUMENTO,
    TELEFONO,
    TIENE_MAYUSCULA,
    TIENE_MINUSCULA,
    TIENE_NUMERO,
)

# ==============================================================================
# POST /usuarios/crear_usuario
# ==============================================================================

class UsuarioCrear(BaseModel):
    """Body del POST /usuarios/crear_usuario."""

    # use_enum_values=True: guarda el texto del enum ("CC") y no el objeto
    # (TipoDocumento.CC), así se compara y se guarda en la BD como un string normal.
    model_config = ConfigDict(use_enum_values=True)

    centro_id: int | None = Field(default=None, gt=0)
    rol_id: int = Field(gt=0)
    cedula_digital: bool | None = None
    # Obligatorios: sin "= None", si no llegan en el body la respuesta es "Campo obligatorio."
    tipo_documento: TipoDocumento  # solo los valores del enum: CC, TI, CE, PA...
    numero_documento: str = Field(min_length=3, max_length=20)
    nombres_usuario: str = Field(min_length=2, max_length=100)
    apellidos_usuario: str = Field(min_length=2, max_length=100)
    edad: int | None = Field(default=None, ge=0, le=120)  # ge = >=, le = <=
    fecha_nacimiento: date  # formato "AAAA-MM-DD", ej: "2000-05-21"
    genero: Genero | None = None
    # Obligatorio porque es el dato con el que se inicia sesión.
    # EmailStr valida el formato del correo (usa la librería email-validator).
    email: EmailStr = Field(max_length=100)
    numero_telefono: str | None = Field(default=None, max_length=20)
    pais: str | None = Field(default=None, max_length=100)
    departamento: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)
    # Si no se envía (o llega null / vacío), el usuario se crea "Activo".
    # validate_default=True: el valor por defecto también pasa por las validaciones,
    # así queda como el texto "Activo" (por use_enum_values).
    estado_usuario: EstadoUsuario = Field(default=EstadoUsuario.ACTIVO, validate_default=True)
    contrasena: str = Field(min_length=8)

    # mode="before": corre ANTES de comparar con el enum, así "cc" o " Cc " llegan como "CC".
    @field_validator("tipo_documento", mode="before")
    @classmethod
    def normalizar_tipo_documento(cls, valor):
        if isinstance(valor, str):
            return valor.strip().upper()
        return valor

    # "masculino", " MASCULINO " -> "Masculino". Vacío ("" o "   ") -> null.
    @field_validator("genero", mode="before")
    @classmethod
    def normalizar_genero(cls, valor):
        if isinstance(valor, str):
            return valor.strip().capitalize() or None
        return valor

    # " activo " -> "Activo". Si llega null o vacío -> "Activo" (valor por defecto).
    @field_validator("estado_usuario", mode="before")
    @classmethod
    def normalizar_estado(cls, valor):
        if isinstance(valor, str):
            valor = valor.strip().capitalize()
        return valor or EstadoUsuario.ACTIVO

    @field_validator("numero_documento")
    @classmethod
    def validar_numero_documento(cls, valor: str) -> str:
        valor = valor.strip().upper()
        if not NUMERO_DOCUMENTO.fullmatch(valor):
            raise ValueError("El número de documento solo puede tener letras y números.")
        return valor

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, valor: str) -> str:
        # Se guarda en minúsculas para que "Ana@Correo.com" y "ana@correo.com"
        # cuenten como el mismo correo.
        return valor.lower()

    @field_validator("nombres_usuario", "apellidos_usuario")
    @classmethod
    def limpiar_nombre(cls, valor: str) -> str:
        valor = valor.strip()
        if len(valor) < 2:
            raise ValueError("Debe tener al menos 2 caracteres.")
        return valor

    @field_validator("fecha_nacimiento")
    @classmethod
    def validar_fecha_nacimiento(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("La fecha de nacimiento no puede ser futura.")
        return valor

    @field_validator("numero_telefono")
    @classmethod
    def validar_telefono(cls, valor: str | None) -> str | None:
        if valor is None:
            return None
        valor = valor.strip()
        if not TELEFONO.fullmatch(valor):
            raise ValueError("El teléfono solo puede tener números (7 a 15) y un '+' opcional al inicio.")
        return valor

    @field_validator("pais", "departamento", "ciudad")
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
        if not TIENE_MAYUSCULA.search(valor):
            raise ValueError("Debe incluir al menos una mayúscula.")
        if not TIENE_MINUSCULA.search(valor):
            raise ValueError("Debe incluir al menos una minúscula.")
        if not TIENE_NUMERO.search(valor):
            raise ValueError("Debe incluir al menos un número.")
        return valor


# ==============================================================================
# POST /usuarios/actualizar_usuario
# ==============================================================================

class UsuarioActualizar(BaseModel):
    """Body del POST /usuarios/actualizar_usuario: todo opcional menos usuario_id.

    No permite cambiar la contraseña, el documento ni el estado (el estado tiene
    su propio endpoint: /usuarios/cambiar_estado_usuario).
    """

    # ConfigDict sirve para configurar cómo se comporta un schema de Pydantic.
    # Los campos (usuario_id: int, email: str…) definen qué datos tiene el schema,
    # y ConfigDict define las reglas generales con las que los procesa.

    # extra="forbid": si llega un campo que no está definido aquí (ej: "contrasena",
    # "tipo_documento", "numero_documento", "estado_usuario", o un nombre mal escrito como "edda"),
    # se rechaza en vez de ignorarlo en silencio.
    # use_enum_values=True: guarda el texto del enum ("Activo"), no el objeto.
    model_config = ConfigDict(extra="forbid", use_enum_values=True)

    usuario_id: int = Field(gt=0)  # obligatorio
    centro_id: int | None = Field(default=None, gt=0)
    rol_id: int | None = Field(default=None, gt=0)
    cedula_digital: bool | None = None
    nombres_usuario: str | None = Field(default=None, min_length=2, max_length=100)
    apellidos_usuario: str | None = Field(default=None, min_length=2, max_length=100)
    edad: int | None = Field(default=None, ge=0, le=120)
    fecha_nacimiento: date | None = None
    genero: Genero | None = None
    email: EmailStr | None = Field(default=None, max_length=100)
    numero_telefono: str | None = Field(default=None, max_length=20)
    pais: str | None = Field(default=None, max_length=100)
    departamento: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)

    # Estos campos son obligatorios en la tabla (NOT NULL): se pueden omitir,
    # pero NO se pueden enviar como null ("rol_id": null). mode="before" corre
    # antes que las demás validaciones, así esas nunca reciben un None.
    @field_validator(
        "rol_id", "nombres_usuario", "apellidos_usuario", "fecha_nacimiento", "email",
        mode="before",
    )
    @classmethod
    def no_permitir_null(cls, valor):
        if valor is None:
            raise ValueError("No puede ser null. Si no quieres cambiarlo, no lo envíes.")
        return valor

    # "masculino", " MASCULINO " -> "Masculino". Vacío ("" o "   ") -> null.
    @field_validator("genero", mode="before")
    @classmethod
    def normalizar_genero(cls, valor):
        if isinstance(valor, str):
            return valor.strip().capitalize() or None
        return valor

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, valor: str) -> str:
        return valor.lower()

    @field_validator("nombres_usuario", "apellidos_usuario")
    @classmethod
    def limpiar_nombre(cls, valor: str) -> str:
        valor = valor.strip()
        if len(valor) < 2:
            raise ValueError("Debe tener al menos 2 caracteres.")
        return valor

    @field_validator("fecha_nacimiento")
    @classmethod
    def validar_fecha_nacimiento(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("La fecha de nacimiento no puede ser futura.")
        return valor

    @field_validator("numero_telefono")
    @classmethod
    def validar_telefono(cls, valor: str | None) -> str | None:
        if valor is None:
            return None
        valor = valor.strip()
        if not TELEFONO.fullmatch(valor):
            raise ValueError("El teléfono solo puede tener números (7 a 15) y un '+' opcional al inicio.")
        return valor

    @field_validator("pais", "departamento", "ciudad")
    @classmethod
    def limpiar_texto_opcional(cls, valor: str | None) -> str | None:
        # Quita espacios; si queda vacío ("" o "   ") se guarda como null.
        if valor is None:
            return None
        valor = valor.strip()
        return valor or None


# ==============================================================================
# POST /usuarios/cambiar_estado_usuario
# ==============================================================================

class UsuarioCambiarEstado(BaseModel):
    """Body del POST /usuarios/cambiar_estado_usuario. Los dos campos son obligatorios."""

    model_config = ConfigDict(extra="forbid", use_enum_values=True)

    usuario_id: int = Field(gt=0)
    estado_usuario: EstadoUsuario  # "Activo" o "Inactivo"

    # " inactivo " -> "Inactivo", antes de comparar con el enum.
    @field_validator("estado_usuario", mode="before")
    @classmethod
    def normalizar_estado(cls, valor):
        if isinstance(valor, str):
            return valor.strip().capitalize()
        return valor


# ==============================================================================
# POST /usuarios/obtener_usuario_por_id
# ==============================================================================

class UsuarioPorId(BaseModel):
    """Body del POST /usuarios/obtener_usuario_por_id."""

    usuario_id: int = Field(gt=0)  # entero mayor que 0


# ==============================================================================
# POST /usuarios/login
# ==============================================================================

class UsuarioLogin(BaseModel):
    """Body del POST /usuarios/login. Aquí no se valida la fortaleza de la contraseña: solo se compara."""

    email: EmailStr
    contrasena: str = Field(min_length=1)

    @field_validator("email")
    @classmethod
    def normalizar_email(cls, valor: str) -> str:
        return valor.lower()
