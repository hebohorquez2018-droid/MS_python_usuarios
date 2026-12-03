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

# Login: tras MAX_INTENTOS fallidos la cuenta se bloquea MINUTOS_BLOQUEO minutos.
MAX_INTENTOS = 3
MINUTOS_BLOQUEO = 5
