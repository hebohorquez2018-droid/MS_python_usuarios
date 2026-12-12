import os

from dotenv import load_dotenv

load_dotenv()

APP_NOMBRE = "MS_python_usuarios"

# Servidor (como process.env.PORT en Node). Si no está en el .env, usa 8000.
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

# Base de datos PostgreSQL
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# JWT: clave con la que se firman los tokens y cuántos minutos duran.
# Sin clave el microservicio no arranca: un token firmado con una clave vacía
# o conocida lo podría falsificar cualquiera.
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("Falta JWT_SECRET en el archivo .env")
JWT_ALGORITMO = "HS256"
JWT_MINUTOS_EXPIRACION = int(os.getenv("JWT_MINUTOS_EXPIRACION", "60"))

# Administrador inicial: lo crea la semilla al arrancar si no hay ningún Administrador.
# Opcionales: si falta el correo o la contraseña, simplemente no se crea.
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_CONTRASENA = os.getenv("ADMIN_CONTRASENA")
ADMIN_TIPO_DOCUMENTO = os.getenv("ADMIN_TIPO_DOCUMENTO", "CC")
ADMIN_NUMERO_DOCUMENTO = os.getenv("ADMIN_NUMERO_DOCUMENTO")
ADMIN_NOMBRES = os.getenv("ADMIN_NOMBRES", "Administrador")
ADMIN_APELLIDOS = os.getenv("ADMIN_APELLIDOS", "Sistema")

# Login: tras MAX_INTENTOS fallidos la cuenta se bloquea MINUTOS_BLOQUEO minutos.
MAX_INTENTOS = 3
MINUTOS_BLOQUEO = 5
