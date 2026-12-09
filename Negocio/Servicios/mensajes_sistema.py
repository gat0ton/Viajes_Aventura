class Mensaje:
    CLAVE_CONTRASENA = "contraseña"
    _MENSAJE_EMPRESA = "VIAJES AVENTURA"
    _SOLICITUD_USUARIO = "Nombre de usuario: "
    _ERROR_BASE_DATOS = "\nError al acceder a la base de datos."

    _MENSAJES = {
        "menus": {
            "login": {
                "empresa": _MENSAJE_EMPRESA,
                "titulo": "INICIO DE SESIÓN",
                "solicitud": {
                    "usuario": _SOLICITUD_USUARIO,
                    CLAVE_CONTRASENA: "Contraseña: ",
                },
                "error": {
                    "cancelado": "\nInicio de sesión cancelado.",
                    "campos_vacios": "\nUsuario y contraseña no pueden estar vacíos.",
                    "base_datos": _ERROR_BASE_DATOS,
                    CLAVE_CONTRASENA: "\nUsuario o contraseña incorrectos.",
                    "intentos_agotados": "\nSe alcanzó el máximo de intentos. Acceso denegado.",
                },
                "info": {
                    "espera": "\nPor favor, espere un momento antes de reintentar...",
                    "intentos_restantes": "Intentos restantes: {restantes}.",
                },
                "exito": "\nInicio de sesión exitoso.",
            },
            "registro": {
                "empresa": _MENSAJE_EMPRESA,
                "titulo": "CONFIGURACIÓN INICIAL",
                "sin_administradores": "El sistema no tiene administradores.",
                "instruccion": "Cree el usuario administrador para comenzar.\n",
                "solicitud": {
                    "usuario": _SOLICITUD_USUARIO,
                    CLAVE_CONTRASENA: "Contraseña (mínimo 10 caracteres, con letras y números): ",
                    "confirmacion": "Repita la contraseña: ",
                    "reintento": "\nPresione Enter para volver a intentarlo...",
                },
                "error": {
                    "cancelado": "\nConfiguración cancelada.",
                    "base_datos": _ERROR_BASE_DATOS,
                    "administrador_existente": "Ya existe un administrador. No se puede crear otro administrador inicial.",
                    "contraseñas_distintas": "Las contraseñas no coinciden.",
                    "contraseña_minima": "La contraseña debe tener al menos {minimo} caracteres.",
                    "contraseña_letra": "La contraseña debe contener al menos una letra.",
                    "contraseña_numero": "La contraseña debe contener al menos un número.",
                    "usuario_y_contraseña_obligatorios": "El usuario y la contraseña son obligatorios.",
                    "usuario_largo": "El nombre de usuario no puede superar los 50 caracteres.",
                    "rol_invalido": "El rol no es válido.",
                    "usuario_existente": "El nombre de usuario ya existe.",
                },
                "exito": "\nAdministrador '{username}' creado correctamente. Ya puede iniciar sesión.",
            },
        },
        "main": {
            "error": {
                "configuracion": "Error: No se pudo configurar la conexión a la base de datos. Revise el archivo .env.",
                "base_datos": "Error al acceder a la base de datos. Revise la configuración del archivo .env.",
            },
            "cancelacion_registro": "\nConfiguración cancelada. Saliendo...",
            "salida": "\nSaliendo del sistema...",
            "acceso_autorizado": "\nAcceso autorizado para {username} ({rol}).",
        },
    }

    @classmethod
    def mostrar(cls, *ruta, **valores):
        mensaje = cls._MENSAJES
        for nivel in ruta:
            mensaje = mensaje[nivel]
        if not isinstance(mensaje, str):
            raise TypeError("La ruta seleccionada no corresponde a un mensaje de texto.")
        return mensaje.format(**valores)
