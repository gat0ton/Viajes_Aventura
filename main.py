from Presentación.login import Login, limpiar_consola
from Persistencia.DAO.conexion_bd import ConexionBD
from Persistencia.DAO.usuario_dao import UsuarioDAO
from Negocio.Servicios.servicio_autenticacion import ServicioAutenticacion
from Negocio.Servicios.mensajes_sistema import Mensaje

# Punto de entrada del login: conecta las capas y ejecuta la autenticación.
def main():

    try:
        conexion = ConexionBD()
    except ValueError:
        limpiar_consola()
        print(Mensaje.mostrar("main", "error", "configuracion"))
        return

    # Persistencia → Negocio → Presentación: cada capa recibe la que está debajo (inyección de dependencias).
    usuario_dao = UsuarioDAO(conexion)
    servicio_autenticacion = ServicioAutenticacion(usuario_dao)
    login = Login(servicio_autenticacion)

    # Si todavía no hay administrador (instalación nueva), se pide crearlo antes del inicio de sesión.
    try:
        hay_administrador = servicio_autenticacion.existe_administrador()
    # ErrorPersistencia hereda de RuntimeError.
    except RuntimeError:
        limpiar_consola()
        print(Mensaje.mostrar("main", "error", "base_datos"))
        return

    while True:
        if not hay_administrador:
            registro_completado = login.crear_primer_administrador()
            if registro_completado is None:
                print(Mensaje.mostrar("main", "cancelacion_registro"))
                return
            if not registro_completado:
                continue
            hay_administrador = True

        usuario = login.iniciar_sesion()
        if usuario is None:
            print(Mensaje.mostrar("main", "salida"))
            return

        print(Mensaje.mostrar(
            "main",
            "acceso_autorizado",
            username=usuario.obtener_identidad(),
            rol=usuario.obtener_rol(),
        ))
        break

if __name__ == "__main__":
    main()