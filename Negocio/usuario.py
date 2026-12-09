# Dominio: representa la identidad y las reglas de autenticación de un usuario.
# No conoce la base de datos, la pantalla ni cómo se calcula el hash de una contraseña:
# las contraseñas le llegan ya transformadas en hash desde el servicio.
class Usuario:

    _ROLES_VALIDOS = {
        "Administrador",
        "Empleado",
        "Agente de Viajes",
        "Cliente",
    }

    def __init__(self, username, password, rol):
        # password guarda el hash de la contraseña, nunca el texto original
        self._username = username
        self._password = password
        self._rol = rol

    # La autenticación se acepta solo si coinciden el usuario y el hash de la contraseña.
    def autenticar(self, username, password):
        return self._username == username and self._password == password

    def obtener_identidad(self):
        return self._username

    def obtener_rol(self):
        return self._rol

    # El servicio lo usa para validar el rol del administrador inicial.
    def tiene_rol_valido(self):
        return self._rol in self._ROLES_VALIDOS