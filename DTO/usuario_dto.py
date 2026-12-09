# DTO: transporta los datos de un usuario entre capas, tal como están en la tabla. No tiene lógica.
class UsuarioDTO:

    def __init__(self, num_usuario, username, password_hash, rol):
        self.num_usuario = num_usuario
        self.username = username
        self.password_hash = password_hash
        self.rol = rol