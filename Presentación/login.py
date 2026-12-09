import getpass
import os
import subprocess
import time
from Negocio.Servicios.mensajes_sistema import Mensaje


def limpiar_consola():
    comando = ["cmd", "/c", "cls"] if os.name == "nt" else ["clear"]
    subprocess.run(comando, check=False)


# Presentación: controla el acceso al sistema. Pide las credenciales y muestra el resultado;
# no consulta la BD ni verifica la clave (eso lo hace el servicio).
class Login:

    _INTENTOS = 3

    def __init__(self, servicio_autenticacion):
        if servicio_autenticacion is None:
            raise ValueError("Login necesita un servicio de autenticación")
        self.servicio = servicio_autenticacion

    def iniciar_sesion(self):

        for restantes in range(self._INTENTOS - 1, -1, -1):
            limpiar_consola()
            print("\n" + "*" * 36)
            print(Mensaje.mostrar("menus", "login", "empresa").center(36))
            print(Mensaje.mostrar("menus", "login", "titulo").center(36))
            print("*" * 36)

            try:
                username = input(Mensaje.mostrar("menus", "login", "solicitud", "usuario")).strip()
                clave = getpass.getpass(Mensaje.mostrar(
                    "menus",
                    "login",
                    "solicitud",
                    Mensaje.CLAVE_CONTRASENA,
                ))
            except (EOFError, KeyboardInterrupt):
                print(Mensaje.mostrar("menus", "login", "error", "cancelado"))
                return None

            if not username or not clave:
                limpiar_consola()
                print(Mensaje.mostrar("menus", "login", "error", "campos_vacios"))
                continue

            # Presentación → Negocio: el servicio consulta la BD y verifica la clave.
            # Devuelve un objeto Usuario (dominio) que desde aquí funciona como la sesión, o None si falla.
            try:
                usuario = self.servicio.autenticar_usuario(username, clave)
            # ErrorPersistencia hereda de RuntimeError.
            except RuntimeError:
                limpiar_consola()
                print(Mensaje.mostrar("menus", "login", "error", "base_datos"))
                return None

            if usuario is not None:
                print(Mensaje.mostrar("menus", "login", "exito"))
                return usuario

            # Espera intencional ante fallos para dificultar ataques de fuerza bruta.
            limpiar_consola()
            print(Mensaje.mostrar("menus", "login", "error", "contraseña"))
            print(Mensaje.mostrar("menus", "login", "info", "espera"))
            time.sleep(2)

            if restantes:
                print(Mensaje.mostrar("menus", "login", "info", "intentos_restantes", restantes=restantes))

        limpiar_consola()
        print(Mensaje.mostrar("menus", "login", "error", "intentos_agotados"))
        return None

    def crear_primer_administrador(self):
        limpiar_consola()
        # Se muestra una sola vez, cuando el sistema todavía no tiene ningún administrador.
        print("\n" + "*" * 44)
        print(Mensaje.mostrar("menus", "registro", "empresa").center(44))
        print(Mensaje.mostrar("menus", "registro", "titulo").center(44))
        print("*" * 44)
        print(Mensaje.mostrar("menus", "registro", "sin_administradores"))
        print(Mensaje.mostrar("menus", "registro", "instruccion"))

        try:
            username = input(Mensaje.mostrar("menus", "registro", "solicitud", "usuario")).strip()
            clave = getpass.getpass(Mensaje.mostrar(
                "menus",
                "registro",
                "solicitud",
                Mensaje.CLAVE_CONTRASENA,
            ))
            confirmacion = getpass.getpass(Mensaje.mostrar("menus", "registro", "solicitud", "confirmacion"))
        except (EOFError, KeyboardInterrupt):
            print(Mensaje.mostrar("menus", "registro", "error", "cancelado"))
            return None

        # Presentación → Negocio: el servicio valida los datos y crea la cuenta solo si no hay administrador.
        try:
            self.servicio.registrar_primer_administrador(username, clave, confirmacion)
        except (ValueError, PermissionError) as error:
            limpiar_consola()
            print(f"\n{error}")
            try:
                input(Mensaje.mostrar("menus", "registro", "solicitud", "reintento"))
            except (EOFError, KeyboardInterrupt):
                print(Mensaje.mostrar("menus", "registro", "error", "cancelado"))
                return None
            return False
        # ErrorPersistencia hereda de RuntimeError.
        except RuntimeError:
            limpiar_consola()
            print(Mensaje.mostrar("menus", "registro", "error", "base_datos"))
            return None

        print(Mensaje.mostrar("menus", "registro", "exito", username=username))
        return True