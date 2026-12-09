from Persistencia.DAO.conexion_bd import ConexionBD, ErrorPersistencia
from DTO.usuario_dto import UsuarioDTO
import pymysql

# Persistencia: única capa que habla con MySQL. Recibe y devuelve DTO, nunca objetos de dominio.
# Cada método sigue los pasos de ConexionBD: conectar → ejecuta_query → commit (si modifica datos)
# → cerrar el cursor. El rollback y la desconexión los hace conectar() automáticamente.
class UsuarioDAO:

    def __init__(self, conexion: ConexionBD):
        if conexion is None:
            raise ValueError("UsuarioDAO necesita una conexión existente.")
        self.conexion = conexion

    def agregar(self, usuario_dto):
        try:
            with self.conexion.conectar() as conexion_activa:                           # 1. Conectar
                cursor = self.conexion.ejecuta_query(                                    # 2. Cursor y query
                    conexion_activa,
                    "INSERT INTO usuario "
                    "(username, passwordHash, rol, nombre, identificacion, correo, "
                    "fecha_nacimiento, pais, codigo_moneda) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (
                        usuario_dto.username,
                        usuario_dto.password_hash,
                        usuario_dto.rol,
                        usuario_dto.nombre,
                        usuario_dto.identificacion,
                        usuario_dto.correo,
                        usuario_dto.fecha_nacimiento,
                        usuario_dto.pais,
                        usuario_dto.codigo_moneda,
                    ),
                )
                try:
                    self.conexion.commit(conexion_activa)                                # 3. Commit
                    usuario_dto.num_usuario = cursor.lastrowid
                finally:
                    cursor.close()
            return usuario_dto                                                           # 4. Cerrada al salir del with
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible registrar el usuario.") from error

    def buscar_por_username(self, username):
        try:
            with self.conexion.conectar() as conexion_activa:                           # 1. Conectar
                cursor = self.conexion.ejecuta_query(                                    # 2. Cursor y query
                    conexion_activa,
                    "SELECT numUsuario, username, passwordHash, rol, nombre, "
                    "identificacion, correo, fecha_nacimiento, pais, codigo_moneda "
                    "FROM usuario WHERE username = %s",
                    (username,),
                )
                try:
                    fila = cursor.fetchone()   # Una consulta SELECT no modifica datos: no necesita commit.
                finally:
                    cursor.close()
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar el usuario.") from error

        if fila is None:
            return None
        return UsuarioDTO(*fila)

    def existe_rol(self, rol):
        try:
            with self.conexion.conectar() as conexion_activa:                           # 1. Conectar
                cursor = self.conexion.ejecuta_query(                                    # 2. Cursor y query
                    conexion_activa,
                    "SELECT 1 FROM usuario WHERE rol = %s LIMIT 1",
                    (rol,),
                )
                try:
                    return cursor.fetchone() is not None
                finally:
                    cursor.close()
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar los usuarios.") from error
