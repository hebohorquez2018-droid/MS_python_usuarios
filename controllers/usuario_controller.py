import logging
from datetime import datetime, timedelta

from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from config import settings
from helpers.constantes import EstadoUsuario
from helpers.seguridad import crear_token, hashear_contrasena, verificar_contrasena
from models import Usuario
from schemas.respuestas_schema import (
    CamposFront,
    EstadoActualizado,
    TokenRespuesta,
    UsuarioActualizado,
    UsuarioRespuesta,
)
from schemas.usuario_schema import (
    UsuarioActualizar,
    UsuarioCambiarEstado,
    UsuarioCrear,
    UsuarioLogin,
    UsuarioPorId,
)
from utils.codigos_internos import respuesta
from utils.codigos_postgres import (
    FOREIGN_KEY_VIOLATION,
    UNIQUE_VIOLATION,
    obtener_codigo,
)
from utils.errores import BloqueadoError, NoAutorizadoError, SinPermisosError

# Logger de uvicorn: los errores salen en consola con el formato "ERROR:    ..."
logger = logging.getLogger("uvicorn.error")


# Creacion de usuario
async def crear_usuario(datos: UsuarioCrear, db: AsyncSession) -> JSONResponse:
    # try/except = try/catch de JavaScript.
    try:
        # Consulta de usuario
        usuarioExistente = (
            await db.scalars(
                select(Usuario).where(
                    Usuario.tipo_documento == datos.tipo_documento,
                    Usuario.numero_documento == datos.numero_documento,
                )
            )
        ).first()

        # Validar existencia de usuario
        if usuarioExistente:
            return respuesta("C00", message="El usuario indicado ya se encuentra registrado")

        # Validar registro de correo
        validarCorreo = (
            await db.scalars(
                select(Usuario).where(
                    Usuario.email == datos.email
                ))
        ).first()

        if validarCorreo:
            return respuesta("C00", message="El correo suministrado ya se encuentra registrado")

        # Creacion de objeto
        # **datos.model_dump(...) es como el spread de JS ({ ...datos }): pasa todos
        # los campos del schema al modelo. Funciona porque se llaman igual en ambos.
        # La contraseña se excluye porque el modelo no tiene "contrasena", sino
        # "hashContrasena", que se agrega aparte ya hasheada.
        # (centro_id llega como None mientras no exista el microservicio de centros.)
        usuario = Usuario(
            **datos.model_dump(exclude={"contrasena"}),
            hashContrasena=await hashear_contrasena(datos.contrasena),
        )

        # Almacenar el usuario
        db.add(usuario) 

        # ejecuta el INSERT y confirma
        await db.commit()  

        return respuesta(
            "E01",
            message="El usuario se ha creado exitosamente",
            data= {
               "id":usuario.usuario_id,
               "tipo_documento":usuario.tipo_documento,
               "numero_documento":usuario.numero_documento
        })

    # Los except se revisan en orden, del más específico al más general.
    except IntegrityError as error:
        # La BD rechazó el INSERT por una regla de la tabla. Pasa, por ejemplo, si dos
        # peticiones registran el mismo correo al mismo tiempo, o si el rol_id no existe.
        await db.rollback()  # deshace la transacción para dejar la sesión limpia
        logger.exception("Error de integridad al crear usuario")

        codigo = obtener_codigo(error)
        if codigo == FOREIGN_KEY_VIOLATION:  # el rol_id no existe en la tabla roles
            return respuesta("C00", message="El rol indicado no existe")
        if codigo == UNIQUE_VIOLATION:  # email o documento repetido
            return respuesta("C00", message="El usuario o el correo ya se encuentra registrado")
        # Otra regla de la tabla (NOT NULL, CHECK...): mensaje genérico.
        return respuesta("C00", message="Los datos no cumplen las reglas de la base de datos")

    except Exception:
        await db.rollback()
        logger.exception("Error inesperado al crear usuario")
        return respuesta("S00")

#==============================================================================================
# Obtener lista de usaurios - Sin filtro
async def listar_usuarios(db: AsyncSession) -> JSONResponse:
    # Equivalente a await Usuario.findAll({ include: Rol }) en Sequelize.
    # Exacto, es el mismo concepto que el populate de Mongoose:

    # Mongoose
    #const usuarios = await Usuario.find().populate("rol").sort({ usuario_id: 1 });

    try:
        # SQLAlchemy con relacion a otra tabla
        usuarios = (await db.scalars(
            select(Usuario).options(selectinload(Usuario.rol)).order_by(Usuario.usuario_id)
        )).all()

        # SQLAlchemy con sin relacion a otra tabla
        # usuarios = (await db.scalars(
        #     select(Usuario).order_by(Usuario.usuario_id)
        # )).all()


        # E03: consulta realizada; si no hay usuarios, data = [].
        return respuesta("E03", data=[UsuarioRespuesta.model_validate(usuario) for usuario in usuarios]
        )

    # Aquí no hay IntegrityError: una consulta (SELECT) no inserta ni modifica datos.
    except SQLAlchemyError:
        # Falla de la base de datos (caída, timeout, columna inexistente...).
        await db.rollback()  # deja la sesión limpia si la transacción quedó fallida
        logger.exception("Error de base de datos al listar usuarios")
        return respuesta("S03")

    except Exception:
        # Cualquier otro error inesperado (ej: un usuario que no encaja en UsuarioRespuesta).
        await db.rollback()
        logger.exception("Error inesperado al listar usuarios")
        return respuesta("S00")

#==============================================================================================
# Obtener lista de usaurios - con datos especificos
async def lista_usuarios_campos_especificos(db: AsyncSession) -> JSONResponse:
    try:
        filas = (await db.execute(
            select(
                Usuario.usuario_id,
                Usuario.rol_id,
                Usuario.nombres_usuario,
                Usuario.email,
            ).order_by(Usuario.usuario_id)
        )).mappings().all()  # mappings(): cada fila como diccionario {"columna": valor}

        return respuesta("E03", data=[dict(fila) for fila in filas])

    # Aquí no hay IntegrityError: una consulta (SELECT) no inserta ni modifica datos.
    except SQLAlchemyError:
        # Falla de la base de datos (caída, timeout, columna inexistente...).
        await db.rollback()  # deja la sesión limpia si la transacción quedó fallida
        logger.exception("Error de base de datos al listar usuarios (campos específicos)")
        return respuesta("S03")

    except Exception:
        await db.rollback()
        logger.exception("Error inesperado al listar usuarios (campos específicos)")
        return respuesta("S00")

#==============================================================================================
# Obtener un usuario por su ID
async def obtener_usuario_por_id(datos: UsuarioPorId, db: AsyncSession) -> JSONResponse:
    # Equivalente a await Usuario.findByPk(id) en Sequelize o findById(id) en Mongoose.
    # Sin selectinload: CamposFront no incluye el rol, así que no hace falta traerlo.
    try:
        usuario = (await db.scalars(
            select(Usuario)
            .where(Usuario.usuario_id == datos.usuario_id)  # filtro: el campo del body
        )).one_or_none()  # el usuario, o None si no existe

        # C04: recurso no encontrado al buscar por ID.
        if usuario is None:
            return respuesta("C04", message="El usuario indicado no existe")

        # E03: consulta realizada. CamposFront decide qué campos se envían.
        return respuesta("E03", data=CamposFront.model_validate(usuario))

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("Error de base de datos al obtener el usuario %s", datos.usuario_id)
        return respuesta("S03")

    except Exception:
        await db.rollback()
        logger.exception("Error inesperado al obtener el usuario %s", datos.usuario_id)
        return respuesta("S00")

#==============================================================================================
# Cambiar el estado de un usuario (Activo / Inactivo)
async def cambiar_estado_usuario(
    datos: UsuarioCambiarEstado, admin_id: int, db: AsyncSession
) -> JSONResponse:
    """admin_id: id del usuario logueado que hace el cambio (viene del token)."""
    try:
        # Un administrador no puede inactivarse a sí mismo: podría quedar el
        # sistema sin nadie que pueda volver a activar usuarios.
        if datos.usuario_id == admin_id and datos.estado_usuario == EstadoUsuario.INACTIVO:
            return respuesta("C00", message="No puedes inactivar tu propio usuario")

        usuario = await db.get(Usuario, datos.usuario_id)
        if usuario is None:
            return respuesta("C04", message="El usuario indicado no existe")

        # Si ya tiene ese estado, no se modifica nada.
        if usuario.estado_usuario == datos.estado_usuario:
            return respuesta("C00", message=f"El usuario ya se encuentra en estado {datos.estado_usuario}")

        usuario.estado_usuario = datos.estado_usuario
        await db.commit()
        await db.refresh(usuario, ["fecha_actualizacion"])

        return respuesta(
            "E04",
            message=f"El estado del usuario ha sido cambiado a {datos.estado_usuario}",
            data=EstadoActualizado(
                usuario_id=usuario.usuario_id,
                estado_usuario=usuario.estado_usuario,
                fecha_actualizacion=usuario.fecha_actualizacion,
            ),
        )

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("Error de base de datos al cambiar el estado del usuario %s", datos.usuario_id)
        return respuesta("S03")

    except Exception:
        await db.rollback()
        logger.exception("Error inesperado al cambiar el estado del usuario %s", datos.usuario_id)
        return respuesta("S00")

#==============================================================================================
# Actualizar un usuario
async def actualizar_usuario(datos: UsuarioActualizar, db: AsyncSession) -> JSONResponse:
    try:
        # 1. Buscar el usuario (db.get busca por llave primaria, como findByPk).
        usuario = await db.get(Usuario, datos.usuario_id)
        if usuario is None:
            return respuesta("C04", message="El usuario indicado no existe")

        # 2. Campos enviados en el body.
        #    exclude_unset=True: solo los que llegaron (los omitidos no se tocan).
        #    (La contraseña no se puede cambiar aquí: UsuarioActualizar no la acepta.)
        enviados = datos.model_dump(exclude_unset=True, exclude={"usuario_id"})

        # 3. De los enviados, quedarse solo con los que tienen un valor DIFERENTE
        #    al de la BD. Si llega "edad": 33 y ya tiene 33, no cuenta como cambio.
        cambios = {
            campo: valor
            for campo, valor in enviados.items()
            if getattr(usuario, campo) != valor
        }

        # 4. Si nada cambió, no se modifica nada.
        if not cambios:
            return respuesta("C00", message="El usuario no ha sido actualizado")

        # 5. Validar que el nuevo correo no lo tenga OTRO usuario.
        if "email" in cambios:
            correo_en_uso = (await db.scalars(
                select(Usuario).where(
                    Usuario.email == cambios["email"],
                    Usuario.usuario_id != usuario.usuario_id,  # excluirse a sí mismo
                )
            )).first()
            if correo_en_uso:
                return respuesta("C00", message="El correo suministrado ya se encuentra registrado")
            
        # 6. Aplicar los cambios al objeto (setattr(usuario, "edad", 34) = usuario.edad = 34).
        for campo, valor in cambios.items():
            setattr(usuario, campo, valor)

        # 7. Guardar. SQLAlchemy genera un UPDATE solo con las columnas modificadas.
        await db.commit()

        # fecha_actualizacion la pone la BD (onupdate): se vuelve a leer para devolverla.
        await db.refresh(usuario, ["fecha_actualizacion"])

        return respuesta(
            "E04",
            message="El usuario ha sido actualizado exitosamente",
            data=UsuarioActualizado(
                usuario_id=usuario.usuario_id,
                campos_actualizados=list(cambios),
                fecha_actualizacion=usuario.fecha_actualizacion,
            ),
        )

    except IntegrityError as error:
        # La BD rechazó el UPDATE: rol inexistente, o correo tomado
        # por otra petición al mismo tiempo.
        await db.rollback()
        codigo = obtener_codigo(error)
        if codigo == FOREIGN_KEY_VIOLATION:
            return respuesta("C00", message="El rol indicado no existe")
        if codigo == UNIQUE_VIOLATION:
            return respuesta("C00", message="El correo suministrado ya se encuentra registrado")
        return respuesta("C00", message="Los datos no cumplen las reglas de la base de datos")

    except SQLAlchemyError:
        await db.rollback()
        logger.exception("Error de base de datos al actualizar el usuario %s", datos.usuario_id)
        return respuesta("S03")

    except Exception:
        await db.rollback()
        logger.exception("Error inesperado al actualizar el usuario %s", datos.usuario_id)
        return respuesta("S00")


async def iniciar_sesion(datos: UsuarioLogin, db: AsyncSession) -> JSONResponse:
    ahora = datetime.now()
    usuario = (
        await db.scalars(select(Usuario).where(Usuario.email == datos.email))
    ).first()

    # Mismo mensaje si no existe o si la clave falla: así no se revela qué correos existen.
    if usuario is None:
        raise NoAutorizadoError("Correo o contraseña incorrectos.")

    if usuario.tiempo_bloqueado and ahora < usuario.tiempo_bloqueado:
        minutos = int((usuario.tiempo_bloqueado - ahora).total_seconds() // 60) + 1
        raise BloqueadoError(
            f"Cuenta bloqueada. Intenta de nuevo en {minutos} minuto(s)."
        )

    if await verificar_contrasena(datos.contrasena, usuario.hashContrasena):
        # El estado se revisa DESPUÉS de validar la contraseña: así, alguien que no
        # conoce la clave no puede averiguar si un correo existe y está inactivo.
        if usuario.estado_usuario == EstadoUsuario.INACTIVO:
            raise SinPermisosError("El usuario se encuentra inactivo. Comunícate con un administrador.")

        usuario.intentos_fallidos = 0
        usuario.tiempo_bloqueado = None
        await db.commit()
        # El token lleva el usuario_id del usuario logueado (ver helpers/seguridad.py).
        # El cliente debe enviarlo en las demás rutas: Authorization: Bearer <token>
        return respuesta(
            "E00",
            data=TokenRespuesta(token=crear_token(usuario))
        )

    usuario.intentos_fallidos += 1
    if usuario.intentos_fallidos >= settings.MAX_INTENTOS:
        usuario.intentos_fallidos = 0
        usuario.tiempo_bloqueado = ahora + timedelta(minutes=settings.MINUTOS_BLOQUEO)
        await db.commit()
        raise BloqueadoError(
            f"Demasiados intentos. Cuenta bloqueada por {settings.MINUTOS_BLOQUEO} minutos."
        )

    await db.commit()
    raise NoAutorizadoError("Correo o contraseña incorrectos.")
