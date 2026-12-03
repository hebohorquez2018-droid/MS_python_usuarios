from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from config import settings
from helpers.seguridad import hashear_contrasena, verificar_contrasena
from models import NombreRol, Rol, Usuario
from schemas.usuario_schema import UsuarioCrear, UsuarioLogin, UsuarioRespuesta
from utils.errores import BloqueadoError, ConflictoError, NoAutorizadoError, NoEncontradoError


def crear_usuario(datos: UsuarioCrear, db: Session) -> UsuarioRespuesta:
    # 1. Validar que no exista otro usuario con el mismo nombre, correo o documento.
    if db.scalars(select(Usuario).where(Usuario.nombreUsuario == datos.nombreUsuario)).first():
        raise ConflictoError("Ese nombre de usuario ya existe.")

    if db.scalars(select(Usuario).where(Usuario.email == datos.email)).first():
        raise ConflictoError("Ese correo ya está registrado.")

    documento_existe = db.scalars(
        select(Usuario).where(
            Usuario.tipoDocumento == datos.tipoDocumento,
            Usuario.numeroDocumento == datos.numeroDocumento,
        )
    ).first()
    if documento_existe:
        raise ConflictoError("Ya existe un usuario con ese documento.")

    # Rol: si no se envía rolUsuarioID, se asigna "Aprendiz" por defecto.
    if datos.rolUsuarioID is None:
        rol = db.scalars(select(Rol).where(Rol.nombre == NombreRol.APRENDIZ)).first()
    else:
        rol = db.get(Rol, datos.rolUsuarioID)  # como findByPk / findById

    if rol is None:
        raise NoEncontradoError("El rol indicado no existe.")
    if not rol.estado:
        raise ConflictoError("El rol indicado está inactivo.")

    # 2. Crear el objeto en memoria (como Usuario.build() en Sequelize).
    usuario = Usuario(
        rolUsuarioID=rol.rolID,
        cedulaDigital=datos.cedulaDigital,
        tipoDocumento=datos.tipoDocumento,
        numeroDocumento=datos.numeroDocumento,
        nombreUsuario=datos.nombreUsuario,
        email=datos.email,
        hashContrasena=hashear_contrasena(datos.contrasena),
        edad=datos.edad,
        genero=datos.genero,
        pais=datos.pais,
        departamento=datos.departamento,
        ciudad=datos.ciudad,
    )

    # 3. Guardar en la base de datos (como usuario.save()).
    try:
        db.add(usuario)      # lo marca como pendiente de guardar
        db.commit()          # ejecuta el INSERT y confirma
    except IntegrityError:
        # Por si dos peticiones crean el mismo usuario, correo o documento al mismo tiempo.
        db.rollback()
        raise ConflictoError("El usuario, correo o documento ya está registrado.")
    db.refresh(usuario)      # trae el id y la fecha que generó la base

    # 4. Responder sin datos sensibles (sin el hash de la contraseña).
    return UsuarioRespuesta.model_validate(usuario)


def listar_usuarios(db: Session) -> list[UsuarioRespuesta]:
    # Equivalente a Usuario.findAll({ include: Rol }) en Sequelize.
    usuarios = db.scalars(
        select(Usuario).options(selectinload(Usuario.rol)).order_by(Usuario.id)
    ).all()
    return [UsuarioRespuesta.model_validate(usuario) for usuario in usuarios]


def iniciar_sesion(datos: UsuarioLogin, db: Session) -> UsuarioRespuesta:
    ahora = datetime.now()
    usuario = db.scalars(select(Usuario).where(Usuario.nombreUsuario == datos.nombreUsuario)).first()

    # Mismo mensaje si no existe o si la clave falla: así no se revela qué usuarios existen.
    if usuario is None:
        raise NoAutorizadoError("Usuario o contraseña incorrectos.")

    if usuario.bloqueadoHasta and ahora < usuario.bloqueadoHasta:
        minutos = int((usuario.bloqueadoHasta - ahora).total_seconds() // 60) + 1
        raise BloqueadoError(f"Cuenta bloqueada. Intenta de nuevo en {minutos} minuto(s).")

    if verificar_contrasena(datos.contrasena, usuario.hashContrasena):
        usuario.intentosFallidos = 0
        usuario.bloqueadoHasta = None
        db.commit()
        db.refresh(usuario)
        return UsuarioRespuesta.model_validate(usuario)

    usuario.intentosFallidos += 1
    if usuario.intentosFallidos >= settings.MAX_INTENTOS:
        usuario.intentosFallidos = 0
        usuario.bloqueadoHasta = ahora + timedelta(minutes=settings.MINUTOS_BLOQUEO)
        db.commit()
        raise BloqueadoError(
            f"Demasiados intentos. Cuenta bloqueada por {settings.MINUTOS_BLOQUEO} minutos."
        )

    db.commit()
    raise NoAutorizadoError("Usuario o contraseña incorrectos.")
