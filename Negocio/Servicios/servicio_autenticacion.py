from Negocio.Servicios.verificador_password import VerificadorPassword
from Negocio.Servicios.mensajes_sistema import Mensaje
from DTO.usuario_dto import UsuarioDTO
from Negocio.usuario import Usuario

ROL_ADMINISTRADOR = "Administrador"
LARGO_MINIMO_CLAVE = 10

# Negocio: recibe las peticiones de la presentación, aplica las reglas y usa el DAO para leer o guardar.
class ServicioAutenticacion:

    def __init__(self, usuario_dao):
        if usuario_dao is None:
            raise ValueError("ServicioAutenticacion necesita un DAO de usuarios.")
        self.usuario_dao = usuario_dao
        self._verificador = VerificadorPassword()

    def autenticar_usuario(self, username, clave):
        if not username or not clave:
            return None

        # 1. Negocio → Persistencia: el DAO busca el usuario y lo devuelve como DTO.
        dto = self.usuario_dao.buscar_por_username(username)
        if dto is None:
            return None

        # 2. DTO → dominio: se crea el objeto Usuario con los datos guardados.
        usuario = Usuario(dto.username, dto.password_hash, dto.rol)

        # 3. El servicio calcula el hash de la clave ingresada con la misma salt; el dominio lo compara.
        if usuario.autenticar(username, self._verificador.generar_como_guardado(clave, dto.password_hash)):
            return usuario
        return None

    def existe_administrador(self):
        # Permite a Main saber si hace falta la configuración inicial.
        return self.usuario_dao.existe_rol(ROL_ADMINISTRADOR)

    def registrar_primer_administrador(self, username, clave, confirmacion):
        # Solo se permite crear el administrador inicial mientras no exista uno.
        if self.existe_administrador():
            raise PermissionError(Mensaje.mostrar("menus", "registro", "error", "administrador_existente"))

        self._registrar(username, clave, confirmacion, ROL_ADMINISTRADOR)

    def _validar_clave(self, clave, confirmacion):
        # La contraseña se escribe dos veces para evitar errores de tipeo.
        if clave != confirmacion:
            raise ValueError(Mensaje.mostrar("menus", "registro", "error", "contraseñas_distintas"))

        # Política de contraseña segura: largo mínimo y combinación de letras y números.
        if len(clave) < LARGO_MINIMO_CLAVE:
            raise ValueError(Mensaje.mostrar(
                "menus",
                "registro",
                "error",
                "contraseña_minima",
                minimo=LARGO_MINIMO_CLAVE,
            ))
        if not any(caracter.isalpha() for caracter in clave):
            raise ValueError(Mensaje.mostrar("menus", "registro", "error", "contraseña_letra"))
        if not any(caracter.isdigit() for caracter in clave):
            raise ValueError(Mensaje.mostrar("menus", "registro", "error", "contraseña_numero"))

    def _registrar(self, username, clave, confirmacion, rol):
        # 1. Validar los datos de entrada.
        if not username or not clave:
            raise ValueError(Mensaje.mostrar("menus", "registro", "error", "usuario_y_contraseña_obligatorios"))
        if len(username) > 50:
            raise ValueError(Mensaje.mostrar("menus", "registro", "error", "usuario_largo"))
        self._validar_clave(clave, confirmacion)

        # 2. Crear el objeto de dominio; la contraseña se transforma en hash antes de entregársela.
        password_hash = self._verificador.generar(clave)
        usuario = Usuario(username, password_hash, rol)

        # 3. El dominio aplica su regla; el servicio informa si la rechazó.
        if not usuario.tiene_rol_valido():
            raise ValueError(Mensaje.mostrar("menus", "registro", "error", "rol_invalido"))
        if self.usuario_dao.buscar_por_username(username) is not None:
            raise ValueError(Mensaje.mostrar("menus", "registro", "error", "usuario_existente"))

        # 4. Dominio → DTO → Persistencia: el DAO recibe un DTO y lo guarda en la BD.
        self.usuario_dao.agregar(UsuarioDTO(None, usuario.obtener_identidad(), password_hash, usuario.obtener_rol()))