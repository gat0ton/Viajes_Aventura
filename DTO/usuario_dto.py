# DTO: transporta los datos de un usuario entre capas, tal como están en la tabla. No tiene lógica.
class UsuarioDTO:

    def __init__(
        self,
        num_usuario,
        username,
        password_hash,
        rol,
        nombre=None,
        identificacion=None,
        correo=None,
        fecha_nacimiento=None,
        pais=None,
        codigo_moneda="CLP",
    ):
        self.num_usuario = num_usuario
        self.username = username
        self.password_hash = password_hash
        self.rol = rol
        self.nombre = nombre
        self.identificacion = identificacion
        self.correo = correo
        self.fecha_nacimiento = fecha_nacimiento
        self.pais = pais
        self.codigo_moneda = codigo_moneda