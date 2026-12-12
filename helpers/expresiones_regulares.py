import re

# Documento: solo letras mayúsculas y números (los pasaportes pueden llevar letras).
# Ej: "1020304050", "AB123456". Se usa después de pasar el valor a mayúsculas.
NUMERO_DOCUMENTO = re.compile(r"[A-Z0-9]+")

# Teléfono: de 7 a 15 números, con un "+" opcional al inicio.
# Ej: "3001234567", "+573001234567".
TELEFONO = re.compile(r"\+?\d{7,15}")

# Contraseña: cada una revisa que exista al menos un carácter de ese tipo.
TIENE_MAYUSCULA = re.compile(r"[A-Z]")
TIENE_MINUSCULA = re.compile(r"[a-z]")
TIENE_NUMERO = re.compile(r"\d")
