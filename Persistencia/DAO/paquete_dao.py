from datetime import date, datetime
from Persistencia.DAO.conexion_bd import ConexionBD, ErrorPersistencia
from DTO.destino_dto import DestinoDTO
from DTO.paquete_dto import PaqueteDTO
import pymysql


class PaqueteDAO:
    _ESTADOS = {"Pendiente de Aprobación", "Aprobado", "Rechazado"}

    def __init__(self, conexion: ConexionBD):
        if conexion is None:
            raise ValueError("PaqueteDAO necesita una conexión existente.")
        self.conexion = conexion

    @staticmethod
    def _fecha(valor):
        if isinstance(valor, datetime):
            return valor.date()
        if isinstance(valor, date):
            return valor
        try:
            return datetime.strptime(str(valor), "%Y-%m-%d").date()
        except (TypeError, ValueError) as error:
            raise ValueError("Las fechas deben tener el formato AAAA-MM-DD.") from error

    @classmethod
    def _validar_fechas(cls, fecha_inicio, fecha_fin):
        if cls._fecha(fecha_fin) <= cls._fecha(fecha_inicio):
            raise ValueError("La fecha de término debe ser posterior a la de inicio.")

    def _obtener_destinos(self, conexion_activa, id_paquete):
        cursor = self.conexion.ejecuta_query(
            conexion_activa,
            "SELECT d.id_destino, d.nombre, d.descripcion, d.ubicacion, "
            "d.costo_base, d.activo FROM destinos d "
            "JOIN paquete_destino pd ON pd.id_destino = d.id_destino "
            "WHERE pd.id_paquete = %s ORDER BY d.id_destino",
            (int(id_paquete),),
        )
        try:
            filas = cursor.fetchall()
        finally:
            cursor.close()
        return [
            DestinoDTO(*fila[:5], activo=fila[5] == "S")
            for fila in filas
        ]

    def _validar_destinos(self, conexion_activa, destinos):
        ids = [
            int(destino.id_destino)
            for destino in destinos
            if destino.id_destino is not None
        ]
        if not ids or len(ids) != len(destinos):
            raise ValueError("El paquete debe incluir destinos existentes.")
        if len(set(ids)) != len(ids):
            raise ValueError("Un destino no puede repetirse en el paquete.")

        placeholders = ", ".join("%s" for _ in ids)
        cursor = self.conexion.ejecuta_query(
            conexion_activa,
            "SELECT id_destino, nombre, descripcion, ubicacion, costo_base, activo "
            f"FROM destinos WHERE activo = 'S' AND id_destino IN ({placeholders}) "
            "FOR UPDATE",
            tuple(ids),
        )
        try:
            filas = cursor.fetchall()
        finally:
            cursor.close()
        if len(filas) != len(ids):
            raise ValueError("Todos los destinos deben existir y estar activos.")

        destinos_db = [
            DestinoDTO(*fila[:5], activo=fila[5] == "S") for fila in filas
        ]
        costo_total = round(sum(float(destino.costo_base) for destino in destinos_db), 2)
        if costo_total <= 0:
            raise ValueError("El costo total del paquete debe ser mayor a cero.")
        return destinos_db, costo_total

    @staticmethod
    def _crear_dto(fila, destinos):
        return PaqueteDTO(
            *fila[:8], activo=fila[8] == "S", destinos=destinos
        )

    def agregar(self, paquete_dto):
        self._validar_fechas(paquete_dto.fecha_inicio, paquete_dto.fecha_fin)
        if int(paquete_dto.cupos_disponibles) < 0:
            raise ValueError("Los cupos disponibles no pueden ser negativos.")
        if paquete_dto.estado != "Pendiente de Aprobación":
            raise ValueError("Los paquetes nuevos deben quedar pendientes de aprobación.")

        try:
            with self.conexion.conectar() as conexion_activa:
                destinos, costo_total = self._validar_destinos(
                    conexion_activa, paquete_dto.destinos
                )
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "INSERT INTO paquetes "
                    "(nombre, fecha_inicio, fecha_fin, cupos_disponibles, "
                    "costo_total, estado, motivo_rechazo, activo) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, 'S')",
                    (
                        paquete_dto.nombre,
                        self._fecha(paquete_dto.fecha_inicio),
                        self._fecha(paquete_dto.fecha_fin),
                        int(paquete_dto.cupos_disponibles),
                        costo_total,
                        paquete_dto.estado,
                        paquete_dto.motivo_rechazo,
                    ),
                )
                try:
                    paquete_dto.id_paquete = cursor.lastrowid
                finally:
                    cursor.close()

                for destino in destinos:
                    cursor = self.conexion.ejecuta_query(
                        conexion_activa,
                        "INSERT INTO paquete_destino (id_paquete, id_destino) "
                        "VALUES (%s, %s)",
                        (paquete_dto.id_paquete, destino.id_destino),
                    )
                    cursor.close()
                self.conexion.commit(conexion_activa)

            paquete_dto.costo_total = costo_total
            paquete_dto.activo = True
            paquete_dto.destinos = destinos
            return paquete_dto
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible registrar el paquete.") from error

    def _listar(self, condiciones="", parametros=()):
        sql = (
            "SELECT id_paquete, nombre, fecha_inicio, fecha_fin, cupos_disponibles, "
            "costo_total, estado, motivo_rechazo, activo FROM paquetes "
            f"{condiciones} ORDER BY fecha_inicio"
        )
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa, sql, parametros
                )
                try:
                    filas = cursor.fetchall()
                finally:
                    cursor.close()
                return [
                    self._crear_dto(
                        fila,
                        self._obtener_destinos(conexion_activa, fila[0]),
                    )
                    for fila in filas
                ]
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar los paquetes.") from error

    def listar_todos(self):
        return self._listar("WHERE activo = 'S'")

    def listar_disponibles_cliente(self):
        return self._listar(
            "WHERE activo = 'S' AND estado = 'Aprobado' "
            "AND cupos_disponibles > 0 AND fecha_inicio >= %s",
            (date.today(),),
        )

    def cambiar_estado_aprobacion(self, id_paquete, nuevo_estado, motivo_rechazo=None):
        if nuevo_estado not in self._ESTADOS:
            raise ValueError("El estado de aprobación no es válido.")
        if nuevo_estado == "Rechazado" and not motivo_rechazo:
            raise ValueError("Debe indicar el motivo del rechazo.")
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT 1 FROM paquetes WHERE id_paquete = %s AND activo = 'S'",
                    (int(id_paquete),),
                )
                try:
                    if cursor.fetchone() is None:
                        raise ValueError("El paquete no existe o está inactivo.")
                finally:
                    cursor.close()
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE paquetes SET estado = %s, motivo_rechazo = %s "
                    "WHERE id_paquete = %s AND activo = 'S'",
                    (nuevo_estado, motivo_rechazo, int(id_paquete)),
                )
                cursor.close()
                self.conexion.commit(conexion_activa)
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible cambiar el estado del paquete.") from error

    def actualizar(self, id_paquete, paquete_dto):
        self._validar_fechas(paquete_dto.fecha_inicio, paquete_dto.fecha_fin)
        if int(paquete_dto.cupos_disponibles) < 0:
            raise ValueError("Los cupos disponibles no pueden ser negativos.")

        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT 1 FROM paquetes WHERE id_paquete = %s AND activo = 'S' "
                    "FOR UPDATE",
                    (int(id_paquete),),
                )
                try:
                    if cursor.fetchone() is None:
                        raise ValueError("El paquete no existe o está inactivo.")
                finally:
                    cursor.close()
                if int(paquete_dto.cupos_disponibles) < 0:
                    raise ValueError("Los cupos disponibles no pueden ser negativos.")

                destinos, costo_total = self._validar_destinos(
                    conexion_activa, paquete_dto.destinos
                )
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE paquetes SET nombre = %s, fecha_inicio = %s, "
                    "fecha_fin = %s, cupos_disponibles = %s, costo_total = %s "
                    "WHERE id_paquete = %s AND activo = 'S'",
                    (
                        paquete_dto.nombre,
                        self._fecha(paquete_dto.fecha_inicio),
                        self._fecha(paquete_dto.fecha_fin),
                        int(paquete_dto.cupos_disponibles),
                        costo_total,
                        int(id_paquete),
                    ),
                )
                cursor.close()
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "DELETE FROM paquete_destino WHERE id_paquete = %s",
                    (int(id_paquete),),
                )
                cursor.close()
                for destino in destinos:
                    cursor = self.conexion.ejecuta_query(
                        conexion_activa,
                        "INSERT INTO paquete_destino (id_paquete, id_destino) "
                        "VALUES (%s, %s)",
                        (int(id_paquete), destino.id_destino),
                    )
                    cursor.close()
                self.conexion.commit(conexion_activa)

            paquete_dto.id_paquete = int(id_paquete)
            paquete_dto.costo_total = costo_total
            paquete_dto.destinos = destinos
            return paquete_dto
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible actualizar el paquete.") from error

    def eliminar(self, id_paquete):
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT 1 FROM paquetes WHERE id_paquete = %s AND activo = 'S' "
                    "FOR UPDATE",
                    (int(id_paquete),),
                )
                try:
                    if cursor.fetchone() is None:
                        raise ValueError("El paquete no existe o ya está inactivo.")
                finally:
                    cursor.close()
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT COUNT(*) FROM reservas "
                    "WHERE id_paquete = %s AND estado = 'Confirmada'",
                    (int(id_paquete),),
                )
                try:
                    if cursor.fetchone()[0]:
                        raise ValueError(
                            "No se puede desactivar un paquete con reservas confirmadas."
                        )
                finally:
                    cursor.close()
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE paquetes SET activo = 'N' "
                    "WHERE id_paquete = %s AND activo = 'S'",
                    (int(id_paquete),),
                )
                try:
                    if cursor.rowcount == 0:
                        raise ValueError("El paquete no existe o ya está inactivo.")
                finally:
                    cursor.close()
                self.conexion.commit(conexion_activa)
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible desactivar el paquete.") from error
