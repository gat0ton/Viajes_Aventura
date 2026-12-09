from contextlib import contextmanager
from dotenv import load_dotenv
from pathlib import Path
import pymysql
import os

class ErrorPersistencia(RuntimeError):
    """Error seguro para comunicar fallos de operaciones con la BD."""

class ConexionBD:
    def __init__(self):
        # Carga el archivo .env de la raíz del proyecto, para que funcione desde cualquier terminal o editor.
        load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=True)

        host = os.getenv("DB_HOST")
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        database = os.getenv("DB_NAME")
        port = os.getenv("DB_PORT")

        if not host or not user or password is None or not database:
            raise ValueError("La configuración de la base de datos está incompleta.")
        try:
            port = int(port or "3306")
        except ValueError as error:
            raise ValueError("El puerto de la base de datos no es válido.") from error

        self.config = {
            "host": host,
            "user": user,
            "password": password,
            "database": database,
            "port": port,
            "autocommit": False,
        }

    @contextmanager
    def conectar(self):
        conexion_bd = None
        try:
            conexion_bd = pymysql.connect(**self.config)
            yield conexion_bd # Pausa la función y le "presta" u otorga un objeto conexión al bloque with.
        except Exception:
            if conexion_bd is not None:
                self.rollback(conexion_bd)
            raise
        finally:
            if conexion_bd is not None:
                self.desconectar(conexion_bd)

    def ejecuta_query(self, conexion_bd, sql, params=None):
        cursor = conexion_bd.cursor()
        if params is None:
            cursor.execute(sql)
        else:
            cursor.execute(sql, params)
        return cursor

    def commit(self, conexion_bd):
        conexion_bd.commit()

    def rollback(self, conexion_bd):
        conexion_bd.rollback()

    def desconectar(self, conexion_bd):
        conexion_bd.close()