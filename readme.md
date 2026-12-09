# Inicio de sesión — EcoTech Solutions

Este proyecto contiene únicamente el inicio de sesión y la configuración del primer administrador. Después de validar las credenciales, muestra la confirmación de acceso y termina; no incluye menús de proyectos ni de recursos humanos.

## Requisitos

- Python 3.12 o superior.
- MySQL o MariaDB.

## Preparación

1. Ejecuta `ViajesAventura.sql`; es el único script de base de datos, define todo el esquema y unifica la tabla `usuario` en `viajes_aventura`.
2. Copia `ejemplo.env` como `.env` y completa los datos de conexión:

   ```text
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=
   DB_NAME=viajes_aventura
   DB_PORT=3306
   ```

3. Instala las dependencias:

   ```powershell
   py -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

## Ejecución

Desde la raíz del proyecto:

```powershell
.venv\Scripts\python.exe main.py
```

Si todavía no existe un usuario con rol `Administrador`, se solicitará crear el primero. La contraseña debe tener al menos 10 caracteres, una letra y un número. Luego se puede iniciar sesión con las credenciales creadas.

El inicio de sesión permite hasta tres intentos, oculta la contraseña al escribirla y usa el mismo mensaje para un usuario inexistente o una contraseña incorrecta. Las contraseñas se guardan como hashes con salt; la conexión y los errores de persistencia se gestionan desde la capa de persistencia.

## Componentes conservados

- `Presentación/login.py`: solicita credenciales y administra los intentos.
- `Negocio/Servicios/servicio_autenticacion.py`: autentica y permite crear el primer administrador.
- `Negocio/Servicios/mensajes_sistema.py`: centraliza los textos que se muestran en pantalla.
- `Negocio/Servicios/verificador_password.py`: genera y verifica hashes de contraseñas.
- `Negocio/usuario.py`: representa la identidad y valida credenciales y rol.
- `Persistencia/DAO/` y `DTO/`: acceso a la tabla de usuarios.
- `main.py`: configura las dependencias y ejecuta el flujo.
