import hashlib
import secrets

class VerificadorPassword:
    # Las contraseñas nunca se guardan tal como las escribe el usuario. Se guarda su "hash" un texto que se obtiene de la contraseña, pero desde el cual no se puede volver a ella.
    
    # Formato guardado:  sha256$<salt>$<hash>   (por ejemplo, "sha256$9f2c...$a3f1...")

    _ALGORITMO = "sha256"
    _BYTES_SALT = 16  # 16 bytes aleatorios = 32 caracteres hexadecimales

    def generar(self, password, salt=None):
        # Sin salt se crea una nueva (al registrar o cambiar la contraseña). Con la salt de un hash guardado se obtiene el mismo resultado, y así se puede comparar al iniciar sesión.
        if salt is None:
            salt = secrets.token_hex(self._BYTES_SALT)
        digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        return f"{self._ALGORITMO}${salt}${digest}"

    def generar_como_guardado(self, password, hash_guardado):
        # Calcula el hash de la contraseña escrita con la misma salt del hash guardado, para que el dominio pueda compararlos.
        # Si el hash guardado no tiene el formato esperado, no hay salt que usar: el resultado no coincidirá y el login se rechaza.
        partes = hash_guardado.split("$")
        salt = partes[1] if len(partes) == 3 else ""
        return self.generar(password, salt)