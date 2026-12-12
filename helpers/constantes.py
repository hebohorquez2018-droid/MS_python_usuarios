from enum import StrEnum


class TipoDocumento(StrEnum):
    CC = "CC"    # Cédula de ciudadanía
    TI = "TI"    # Tarjeta de identidad
    CE = "CE"    # Cédula de extranjería
    PA = "PA"    # Pasaporte
    PEP = "PEP"  # Permiso especial de permanencia
    PPT = "PPT"  # Permiso por protección temporal


class Genero(StrEnum):
    MASCULINO = "Masculino"
    FEMENINO = "Femenino"
    OTRO = "Otro"


class EstadoUsuario(StrEnum):
    ACTIVO = "Activo"
    INACTIVO = "Inactivo"


class Permisos(StrEnum):
    """Permisos del microservicio: uno por endpoint protegido.

    El texto es el "codigo" que se guarda en la tabla permisos. Al arrancar, las
    semillas crean en la BD los que falten (helpers/semillas.py).
    Para proteger un endpoint nuevo: agrega aquí su permiso, agrégalo a
    PERMISOS_INICIALES y úsalo en la ruta con requiere_permiso(...).
    """

    USUARIOS_CREAR = "usuarios.crear"
    USUARIOS_LISTAR = "usuarios.listar"
    USUARIOS_LISTAR_CAMPOS_ESPECIFICOS = "usuarios.listar_campos_especificos"
    USUARIOS_OBTENER_POR_ID = "usuarios.obtener_por_id"
    USUARIOS_ACTUALIZAR = "usuarios.actualizar"
    USUARIOS_CAMBIAR_ESTADO = "usuarios.cambiar_estado"


# Descripción de cada permiso y qué roles lo reciben la PRIMERA vez que se crea.
# Después, las asignaciones se manejan en la tabla roles_permisos: las semillas no
# vuelven a agregar un permiso que le hayas quitado a un rol.
# (Se usan los textos de los roles: "Administrador", "Instructor", "Aprendiz".)
PERMISOS_INICIALES: dict[Permisos, dict] = {
    Permisos.USUARIOS_CREAR: {
        "descripcion": "Crear usuarios",
        "roles": ["Administrador"],
    },
    Permisos.USUARIOS_LISTAR: {
        "descripcion": "Listar usuarios con todos sus datos",
        "roles": ["Administrador"],
    },
    Permisos.USUARIOS_LISTAR_CAMPOS_ESPECIFICOS: {
        "descripcion": "Listar usuarios con datos específicos",
        "roles": ["Administrador"],
    },
    Permisos.USUARIOS_OBTENER_POR_ID: {
        "descripcion": "Consultar un usuario por su ID",
        "roles": ["Administrador"],
    },
    Permisos.USUARIOS_ACTUALIZAR: {
        "descripcion": "Actualizar los datos de un usuario",
        "roles": ["Administrador"],
    },
    Permisos.USUARIOS_CAMBIAR_ESTADO: {
        "descripcion": "Activar o inactivar un usuario",
        "roles": ["Administrador"],
    },
}
