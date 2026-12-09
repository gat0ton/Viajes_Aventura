from datetime import date
import re
from Persistencia.DAO.conexion_bd import ConexionBD, ErrorPersistencia
from DTO.reserva_dto import ReservaDTO
import pymysql


class ReservaDAO:
    def __init__(self, conexion: ConexionBD):
        if conexion is None:
            raise ValueError("ReservaDAO necesita una conexión existente.")
        self.conexion = conexion

    def agregar(self, reserva_dto):
        if float(reserva_dto.monto_local) <= 0:
            raise ValueError("El monto local de la reserva debe ser mayor a cero.")
        if float(reserva_dto.tasa_usd) <= 0:
            raise ValueError("La tasa de cambio debe ser mayor a cero.")
        if float(reserva_dto.monto_usd) <= 0:
            raise ValueError("El monto en USD debe ser mayor a cero.")
        moneda = str(reserva_dto.moneda_usuario).upper()
        if re.fullmatch(r"[A-Z]{3}", moneda) is None:
            raise ValueError("La moneda debe ser un código de tres letras.")

        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT nombre, fecha_inicio, cupos_disponibles, estado, activo "
                    "FROM paquetes WHERE id_paquete = %s FOR UPDATE",
                    (int(reserva_dto.id_paquete),),
                )
                try:
                    paquete = cursor.fetchone()
                finally:
                    cursor.close()
                if paquete is None or paquete[3] != "Aprobado" or paquete[4] != "S":
                    raise ValueError("El paquete no existe, está inactivo o no está aprobado.")
                if paquete[1] < date.today():
                    raise ValueError("El paquete ya comenzó.")
                if int(paquete[2]) <= 0:
                    raise ValueError("El paquete no tiene cupos disponibles.")

                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT rol FROM usuario WHERE numUsuario = %s",
                    (int(reserva_dto.id_cliente),),
                )
                try:
                    cliente = cursor.fetchone()
                finally:
                    cursor.close()
                if cliente is None or cliente[0] != "Cliente":
                    raise ValueError("Solo un usuario con rol Cliente puede reservar.")

                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "INSERT INTO reservas "
                    "(id_cliente, id_paquete, moneda_usuario, monto_local, tasa_usd, "
                    "monto_usd, estado) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'Confirmada')",
                    (
                        int(reserva_dto.id_cliente),
                        int(reserva_dto.id_paquete),
                        moneda,
                        float(reserva_dto.monto_local),
                        float(reserva_dto.tasa_usd),
                        float(reserva_dto.monto_usd),
                    ),
                )
                try:
                    reserva_dto.id_reserva = cursor.lastrowid
                finally:
                    cursor.close()

                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE paquetes SET cupos_disponibles = cupos_disponibles - 1 "
                    "WHERE id_paquete = %s AND cupos_disponibles > 0",
                    (int(reserva_dto.id_paquete),),
                )
                try:
                    if cursor.rowcount != 1:
                        raise ValueError("El paquete no tiene cupos disponibles.")
                finally:
                    cursor.close()
                self.conexion.commit(conexion_activa)

            reserva_dto.estado = "Confirmada"
            reserva_dto.nombre_paquete = paquete[0]
            return reserva_dto
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible registrar la reserva.") from error

    def cancelar_reserva(self, id_reserva, id_cliente):
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "SELECT r.id_paquete, r.estado, p.fecha_inicio "
                    "FROM reservas r JOIN paquetes p ON p.id_paquete = r.id_paquete "
                    "WHERE r.id_reserva = %s AND r.id_cliente = %s FOR UPDATE",
                    (int(id_reserva), int(id_cliente)),
                )
                try:
                    reserva = cursor.fetchone()
                finally:
                    cursor.close()
                if reserva is None:
                    raise ValueError("La reserva no existe en el historial del cliente.")
                if reserva[1] != "Confirmada":
                    raise ValueError("Solo se pueden cancelar reservas confirmadas.")
                if reserva[2] <= date.today():
                    raise ValueError("Solo se pueden cancelar reservas con inicio futuro.")

                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE reservas SET estado = 'Cancelada' "
                    "WHERE id_reserva = %s AND estado = 'Confirmada'",
                    (int(id_reserva),),
                )
                try:
                    if cursor.rowcount != 1:
                        raise ValueError("La reserva ya no está confirmada.")
                finally:
                    cursor.close()
                cursor = self.conexion.ejecuta_query(
                    conexion_activa,
                    "UPDATE paquetes SET cupos_disponibles = cupos_disponibles + 1 "
                    "WHERE id_paquete = %s",
                    (int(reserva[0]),),
                )
                cursor.close()
                self.conexion.commit(conexion_activa)
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible cancelar la reserva.") from error

    def listar_por_cliente(self, id_cliente):
        sql = (
            "SELECT r.id_reserva, r.id_cliente, r.id_paquete, r.fecha_emision, "
            "r.moneda_usuario, r.monto_local, r.tasa_usd, r.monto_usd, r.estado, "
            "p.nombre, u.nombre, u.correo, p.fecha_inicio, p.fecha_fin "
            "FROM reservas r JOIN paquetes p ON p.id_paquete = r.id_paquete "
            "JOIN usuario u ON u.numUsuario = r.id_cliente "
            "WHERE r.id_cliente = %s ORDER BY r.fecha_emision DESC"
        )
        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa, sql, (int(id_cliente),)
                )
                try:
                    filas = cursor.fetchall()
                finally:
                    cursor.close()
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar las reservas del cliente.") from error
        return [ReservaDTO(*fila) for fila in filas]

    def listar_globales(self, estado=None, id_paquete=None):
        if estado is not None and estado not in {"Confirmada", "Cancelada"}:
            raise ValueError("El estado de reserva no es válido.")

        sql = (
            "SELECT r.id_reserva, r.id_cliente, r.id_paquete, r.fecha_emision, "
            "r.moneda_usuario, r.monto_local, r.tasa_usd, r.monto_usd, r.estado, "
            "p.nombre, u.nombre, u.correo, p.fecha_inicio, p.fecha_fin "
            "FROM reservas r JOIN paquetes p ON p.id_paquete = r.id_paquete "
            "JOIN usuario u ON u.numUsuario = r.id_cliente WHERE 1 = 1"
        )
        parametros = []
        if estado is not None:
            sql += " AND r.estado = %s"
            parametros.append(estado)
        if id_paquete is not None:
            sql += " AND r.id_paquete = %s"
            parametros.append(int(id_paquete))
        sql += " ORDER BY r.fecha_emision DESC"

        try:
            with self.conexion.conectar() as conexion_activa:
                cursor = self.conexion.ejecuta_query(
                    conexion_activa, sql, tuple(parametros)
                )
                try:
                    filas = cursor.fetchall()
                finally:
                    cursor.close()
        except pymysql.MySQLError as error:
            raise ErrorPersistencia("No fue posible consultar las reservas.") from error
        return [ReservaDTO(*fila) for fila in filas]
