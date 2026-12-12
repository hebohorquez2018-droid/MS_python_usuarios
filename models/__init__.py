# Se importan todos los modelos aquí para que SQLAlchemy los conozca
# (necesario para las relaciones entre tablas y para create_all).
from models.permiso_model import Permiso, roles_permisos
from models.rol_model import NombreRol, Rol
from models.usuario_model import Usuario
