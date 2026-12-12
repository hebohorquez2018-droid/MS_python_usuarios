"""Schemas de RESPUESTAS: los datos que cada ruta devuelve en "data".

Definen qué campos salen hacia el cliente (y cuáles no, como la contraseña).
Las peticiones están en usuario_schema.py.
"""

from datetime import date, datetime
from pydantic import BaseModel, ConfigDict
from models.rol_model import NombreRol


# ==============================================================================
# Usuario completo (crear, listar, login)
# ==============================================================================

class RolRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    rolID: int
    nombre: NombreRol
    estado: bool


class UsuarioRespuesta(BaseModel):
    """Usuario completo con su rol (crear, listar, login). Nunca incluye la contraseña."""

    # ConfigDict sirve para configurar cómo se comporta un schema de Pydantic.
    # Los campos (usuario_id: int, email: str…) definen qué datos tiene el schema,
    #  y ConfigDict define las reglas generales con las que los procesa.

    model_config = ConfigDict(from_attributes=True)

    # El JSON de respuesta sale en este mismo orden.
    usuario_id: int
    centro_id: int | None
    rol_id: int
    rol: RolRespuesta  # el rol completo, anidado
    cedula_digital: bool | None
    tipo_documento: str
    numero_documento: str
    nombres_usuario: str
    apellidos_usuario: str
    edad: int | None
    fecha_nacimiento: date
    genero: str | None
    email: str | None
    numero_telefono: str | None
    pais: str | None
    departamento: str | None
    ciudad: str | None
    estado_usuario: str | None
    fecha_creacion: datetime | None
    fecha_actualizacion: datetime | None


# ==============================================================================
# POST /usuarios/lista_usuarios_campos_especificos
# ==============================================================================

class UsuarioCamposEspecificos(BaseModel):
    """Respuesta de /lista_usuarios_campos_especificos: solo estos campos.

    Debe tener los mismos campos que el select(...) de lista_usuarios_campos_especificos.
    """

    usuario_id: int
    rol_id: int
    nombres_usuario: str
    email: str | None


# ==============================================================================
# POST /usuarios/obtener_usuario_por_id
# ==============================================================================

class CamposFront(BaseModel):
    """Respuesta de /obtener_usuario_por_id: solo los datos que necesita el front."""

    # from_attributes=True: permite crear el schema desde un objeto de SQLAlchemy
    # (lee usuario.usuario_id, usuario.email...). Sin esto, model_validate(usuario)
    # falla porque Pydantic solo sabría leer diccionarios.
    model_config = ConfigDict(from_attributes=True)

    usuario_id: int
    tipo_documento: str
    nombres_usuario: str
    apellidos_usuario: str
    email: str | None


# ==============================================================================
# POST /usuarios/actualizar_usuario
# ==============================================================================

class UsuarioActualizado(BaseModel):
    """Respuesta del POST /usuarios/actualizar_usuario cuando sí hubo cambios."""

    usuario_id: int
    campos_actualizados: list[str]  # ej: ["edad", "ciudad"]
    fecha_actualizacion: datetime | None


# ==============================================================================
# POST /usuarios/cambiar_estado_usuario
# ==============================================================================

class EstadoActualizado(BaseModel):
    """Respuesta del POST /usuarios/cambiar_estado_usuario."""

    usuario_id: int
    estado_usuario: str
    fecha_actualizacion: datetime | None


# ==============================================================================
# POST /usuarios/login
# ==============================================================================

class TokenRespuesta(BaseModel):
    """Respuesta del login exitoso: el token JWT para consumir las demás rutas."""

    token: str
