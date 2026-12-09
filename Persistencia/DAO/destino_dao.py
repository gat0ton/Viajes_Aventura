from Persistencia.DAO.conexion_bd import ConexionBD, ErrorPersistencia
from DTO.destino_dto import DestinoDTO
import pymysql


class DestinoDAO:
    def __init__(self, conexion: ConexionBD):
        if conexion is None:
            raise ValueError("DestinoDAO necesita una conexión existente.")
        self.conexion = conexion

    @staticmethod
    def _crear_dto(fila):
        id_destino, nombre, descripcion, ubicacion, costo_base, activo = fila
        return DestinoDTO(
            id_destino, nombre, descripcion, ubicacion, costo_base, activo == "S"
        )

    def agregar(self, destino_dto):
        sql = (
            "INSERT INTO destinos "
            "(nombre, descripcion, ubicacion, costo_base, activo) "
            "VALUES (%s, %s, %s, %s, 'S')"
        )
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    sql,
                    (
                        destino_dto.nombre,
                        destino_dto.descripcion,
                        destino_dto.ubicacion,
                        destino_dto.costo_base,
                    ),
                )
                try:
                    destino_dto.id_destino = cursor.lastrowid
                    destino_dto.activo = True
                    self.conexion.commit(conexion_activa)
                finally:
                    cursor.close()
            return destino_dto
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible registrar el destino.") from error

    def buscar_por_id(self, id_destino, incluir_inactivo=False):
        sql = (
            "SELECT id_destino, nombre, descripcion, ubicacion, costo_base, activo "
            "FROM destinos WHERE id_destino = %s"
        )
        if not incluir_inactivo:
            sql += " AND activo = 'S'"
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa, sql, (int(id_destino),)
                )
                try:
                    fila = cursor.fetchone()
                finally:
                    cursor.close()
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar el destino.") from error
        return None if fila is None else self._crear_dto(fila)

    def listar_activos(self):
        sql = (
            "SELECT id_destino, nombre, descripcion, ubicacion, costo_base, activo "
            "FROM destinos WHERE activo = 'S' ORDER BY id_destino"
        )
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(conexion_activa, sql)
                try:
                    filas = cursor.fetchall()
                finally:
                    cursor.close()
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar los destinos.") from error
        return [self._crear_dto(fila) for fila in filas]

    def obtener_por_ids(self, ids_destino):
        ids = tuple(dict.fromkeys(int(id_destino) for id_destino in ids_destino))
        if not ids:
            return []
        placeholders = ", ".join("%s" for _ in ids)
        sql = (
            "SELECT id_destino, nombre, descripcion, ubicacion, costo_base, activo "
            f"FROM destinos WHERE activo = 'S' AND id_destino IN ({placeholders}) "
            "ORDER BY id_destino"
        )
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(conexion_activa, sql, ids)
                try:
                    filas = cursor.fetchall()
                finally:
                    cursor.close()
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar los destinos.") from error
        return [self._crear_dto(fila) for fila in filas]

    def actualizar(self, destino_dto):
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT 1 FROM destinos WHERE id_destino = %s AND activo = 'S'",
                    (int(destino_dto.id_destino),),
                )
                try:
                    if cursor.fetchone() is None:
                        raise ValueError("El destino no existe o está inactivo.")
                finally:
                    cursor.close()

                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE destinos SET nombre = %s, descripcion = %s, "
                    "ubicacion = %s, costo_base = %s "
                    "WHERE id_destino = %s AND activo = 'S'",
                    (
                        destino_dto.nombre,
                        destino_dto.descripcion,
                        destino_dto.ubicacion,
                        destino_dto.costo_base,
                        int(destino_dto.id_destino),
                    ),
                )
                cursor.close()
                self.conexion.commit(conexion_activa)
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible actualizar el destino.") from error

    def eliminar(self, id_destino):
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT 1 FROM destinos WHERE id_destino = %s AND activo = 'S' "
                    "FOR UPDATE",
                    (int(id_destino),),
                )
                try:
                    if cursor.fetchone() is None:
                        raise ValueError("El destino no existe o ya está inactivo.")
                finally:
                    cursor.close()

                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT COUNT(*) FROM paquete_destino pd "
                    "JOIN paquetes p ON p.id_paquete = pd.id_paquete "
                    "WHERE pd.id_destino = %s AND p.activo = 'S' "
                    "AND p.estado IN ('Pendiente de Aprobación', 'Aprobado')",
                    (int(id_destino),),
                )
                try:
                    en_uso = cursor.fetchone()[0]
                finally:
                    cursor.close()
                if en_uso:
                    raise ValueError(
                        "No se puede desactivar un destino asociado a paquetes vigentes."
                    )

                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE destinos SET activo = 'N' "
                    "WHERE id_destino = %s AND activo = 'S'",
                    (int(id_destino),),
                )
                try:
                    if cursor.rowcount == 0:
                        raise ValueError("El destino no existe o ya está inactivo.")
                finally:
                    cursor.close()
                self.conexion.commit(conexion_activa)
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible desactivar el destino.") from error
