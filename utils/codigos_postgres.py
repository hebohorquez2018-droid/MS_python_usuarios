"""Códigos de error SQLSTATE de PostgreSQL.

Son estándar (documentación oficial de PostgreSQL, Apéndice A "PostgreSQL Error Codes"):
no cambian entre proyectos ni versiones. Los dos primeros caracteres indican la clase.

Uso:
    from sqlalchemy.exc import IntegrityError
    from utils.codigos_postgres import FOREIGN_KEY_VIOLATION, UNIQUE_VIOLATION, obtener_codigo

    except IntegrityError as error:
        if obtener_codigo(error) == FOREIGN_KEY_VIOLATION:
            ...

Cómo los agrupa SQLAlchemy:
    23xxx            -> IntegrityError
    22xxx            -> DataError
    42xxx            -> ProgrammingError
    08xxx, 53xxx...  -> OperationalError
"""

from sqlalchemy.exc import DBAPIError

# ---------- Clase 23: reglas de la tabla (IntegrityError) ----------
INTEGRITY_CONSTRAINT_VIOLATION = "23000"  # error general de integridad
RESTRICT_VIOLATION = "23001"              # se viola una regla ON DELETE/UPDATE RESTRICT
NOT_NULL_VIOLATION = "23502"              # NULL en una columna nullable=False
FOREIGN_KEY_VIOLATION = "23503"           # llave foránea a un registro que no existe (ej: rol_id 999)
UNIQUE_VIOLATION = "23505"                # valor duplicado en columna unique (email, documento)
CHECK_VIOLATION = "23514"                 # no se cumple una regla CHECK (ej: edad >= 0)
EXCLUSION_VIOLATION = "23P01"             # se viola una restricción EXCLUDE

# ---------- Clase 22: datos inválidos (DataError) ----------
STRING_DATA_RIGHT_TRUNCATION = "22001"    # texto más largo que el VARCHAR(n)
NUMERIC_VALUE_OUT_OF_RANGE = "22003"      # número fuera del rango del tipo
INVALID_DATETIME_FORMAT = "22007"         # fecha con formato inválido
DATETIME_FIELD_OVERFLOW = "22008"         # fecha fuera de rango (ej: mes 13)
DIVISION_BY_ZERO = "22012"                # división por cero
INVALID_TEXT_REPRESENTATION = "22P02"     # texto que no se puede convertir (ej: 'abc' a número)

# ---------- Clase 08: conexión ----------
CONNECTION_EXCEPTION = "08000"            # error general de conexión
CONNECTION_DOES_NOT_EXIST = "08003"       # se usó una conexión ya cerrada
SQLCLIENT_UNABLE_TO_ESTABLISH_SQLCONNECTION = "08001"  # no se pudo conectar
CONNECTION_FAILURE = "08006"              # la conexión se cayó en medio de una operación

# ---------- Acceso y autenticación ----------
INVALID_AUTHORIZATION_SPECIFICATION = "28000"  # usuario de la BD inexistente o sin acceso
INVALID_PASSWORD = "28P01"                # contraseña de la BD incorrecta (DB_PASSWORD)
INVALID_CATALOG_NAME = "3D000"            # la base de datos (DB_NAME) no existe
INSUFFICIENT_PRIVILEGE = "42501"          # sin permisos sobre la tabla u operación

# ---------- Clase 42: errores en la consulta (ProgrammingError) ----------
SYNTAX_ERROR = "42601"                    # SQL mal escrito
UNDEFINED_TABLE = "42P01"                 # la tabla no existe
UNDEFINED_COLUMN = "42703"                # la columna no existe (modelo desalineado con la tabla)
UNDEFINED_FUNCTION = "42883"              # función SQL inexistente o con tipos incorrectos
DUPLICATE_TABLE = "42P07"                 # se intentó crear una tabla que ya existe

# ---------- Transacciones y concurrencia ----------
IN_FAILED_SQL_TRANSACTION = "25P02"       # se siguió usando una transacción que ya falló (falta rollback)
SERIALIZATION_FAILURE = "40001"           # conflicto entre transacciones simultáneas (se puede reintentar)
DEADLOCK_DETECTED = "40P01"               # bloqueo mutuo entre transacciones (se puede reintentar)

# ---------- Recursos del servidor ----------
DISK_FULL = "53100"                       # disco del servidor lleno
TOO_MANY_CONNECTIONS = "53300"            # PostgreSQL llegó a su límite de conexiones
QUERY_CANCELED = "57014"                  # consulta cancelada (ej: superó statement_timeout)
ADMIN_SHUTDOWN = "57P01"                  # apagaron o reiniciaron PostgreSQL
CANNOT_CONNECT_NOW = "57P03"              # PostgreSQL está arrancando, aún no acepta conexiones


def obtener_codigo(error: DBAPIError) -> str | None:
    """Devuelve el código SQLSTATE de un error de SQLAlchemy (IntegrityError, DataError...).

    error.orig es el error original del driver: asyncpg guarda el código en "sqlstate"
    y psycopg en "pgcode"; se revisan los dos. Devuelve None si no hay código
    (por ejemplo, cuando PostgreSQL está apagado y nunca llegó a responder).
    """
    return getattr(error.orig, "sqlstate", None) or getattr(error.orig, "pgcode", None)
