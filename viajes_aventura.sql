CREATE DATABASE IF NOT EXISTS viajes_aventura
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE viajes_aventura;

CREATE TABLE IF NOT EXISTS usuario (
    numUsuario       INT AUTO_INCREMENT PRIMARY KEY,
    username         VARCHAR(50) NOT NULL UNIQUE,
    -- Formato sha256$<salt>$<hash>, compatible con el verificador del login.
    passwordHash     VARCHAR(255) NOT NULL,
    rol              VARCHAR(25) NOT NULL,
    nombre           VARCHAR(120),
    identificacion   VARCHAR(20),
    correo           VARCHAR(120),
    fecha_nacimiento DATE,
    pais             VARCHAR(80),
    codigo_moneda    CHAR(3) NOT NULL DEFAULT 'CLP',
    fecha_creacion   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_usuario_identificacion (identificacion),
    UNIQUE KEY uq_usuario_correo (correo),
    CONSTRAINT chk_usuario_rol
        CHECK (rol IN ('Administrador', 'Empleado', 'Agente de Viajes', 'Cliente')),
    CONSTRAINT chk_usuario_correo
        CHECK (correo IS NULL OR INSTR(correo, '@') > 1),
    CONSTRAINT chk_usuario_moneda
        CHECK (codigo_moneda REGEXP '^[A-Z]{3}$')
) ENGINE = InnoDB;

DELIMITER $$
DROP PROCEDURE IF EXISTS preparar_usuario_unificado$$
CREATE PROCEDURE preparar_usuario_unificado()
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND column_name = 'nombre'
    ) THEN
        ALTER TABLE usuario ADD COLUMN nombre VARCHAR(120) NULL;
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND column_name = 'identificacion'
    ) THEN
        ALTER TABLE usuario ADD COLUMN identificacion VARCHAR(20) NULL;
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.statistics
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND index_name = 'uq_usuario_identificacion'
    ) THEN
        ALTER TABLE usuario ADD UNIQUE KEY uq_usuario_identificacion (identificacion);
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND column_name = 'correo'
    ) THEN
        ALTER TABLE usuario ADD COLUMN correo VARCHAR(120) NULL;
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.statistics
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND index_name = 'uq_usuario_correo'
    ) THEN
        ALTER TABLE usuario ADD UNIQUE KEY uq_usuario_correo (correo);
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND column_name = 'fecha_nacimiento'
    ) THEN
        ALTER TABLE usuario ADD COLUMN fecha_nacimiento DATE NULL;
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND column_name = 'pais'
    ) THEN
        ALTER TABLE usuario ADD COLUMN pais VARCHAR(80) NULL;
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND column_name = 'codigo_moneda'
    ) THEN
        ALTER TABLE usuario
            ADD COLUMN codigo_moneda CHAR(3) NOT NULL DEFAULT 'CLP';
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND column_name = 'fecha_creacion'
    ) THEN
        ALTER TABLE usuario
            ADD COLUMN fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;
    END IF;

    ALTER TABLE usuario MODIFY rol VARCHAR(25) NOT NULL;
    IF EXISTS (
        SELECT 1 FROM information_schema.table_constraints
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND constraint_name = 'chk_usuario_rol'
    ) THEN
        ALTER TABLE usuario DROP CHECK chk_usuario_rol;
    END IF;
    ALTER TABLE usuario
        ADD CONSTRAINT chk_usuario_rol
        CHECK (rol IN ('Administrador', 'Empleado', 'Agente de Viajes', 'Cliente'));

    IF NOT EXISTS (
        SELECT 1 FROM information_schema.table_constraints
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND constraint_name = 'chk_usuario_correo'
    ) THEN
        ALTER TABLE usuario
            ADD CONSTRAINT chk_usuario_correo
            CHECK (correo IS NULL OR INSTR(correo, '@') > 1);
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.table_constraints
        WHERE table_schema = DATABASE() AND table_name = 'usuario'
          AND constraint_name = 'chk_usuario_moneda'
    ) THEN
        ALTER TABLE usuario
            ADD CONSTRAINT chk_usuario_moneda
            CHECK (codigo_moneda REGEXP '^[A-Z]{3}$');
    END IF;
END$$
DELIMITER ;

CALL preparar_usuario_unificado();
DROP PROCEDURE preparar_usuario_unificado;

DELIMITER $$
DROP TRIGGER IF EXISTS trg_validar_usuario_insert$$
CREATE TRIGGER trg_validar_usuario_insert
BEFORE INSERT ON usuario
FOR EACH ROW
BEGIN
    IF NEW.rol IN ('Agente de Viajes', 'Cliente')
       AND (NEW.nombre IS NULL OR NEW.identificacion IS NULL OR NEW.correo IS NULL
            OR NEW.fecha_nacimiento IS NULL OR NEW.pais IS NULL) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El perfil del viajero debe estar completo.';
    END IF;
    IF NEW.fecha_nacimiento IS NOT NULL
       AND (NEW.fecha_nacimiento > CURRENT_DATE
            OR TIMESTAMPDIFF(YEAR, NEW.fecha_nacimiento, CURRENT_DATE) < 18
            OR TIMESTAMPDIFF(YEAR, NEW.fecha_nacimiento, CURRENT_DATE) >= 100) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El usuario debe tener entre 18 y 99 años.';
    END IF;
END$$

DROP TRIGGER IF EXISTS trg_validar_usuario_update$$
CREATE TRIGGER trg_validar_usuario_update
BEFORE UPDATE ON usuario
FOR EACH ROW
BEGIN
    IF NEW.rol IN ('Agente de Viajes', 'Cliente')
       AND (NEW.nombre IS NULL OR NEW.identificacion IS NULL OR NEW.correo IS NULL
            OR NEW.fecha_nacimiento IS NULL OR NEW.pais IS NULL) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El perfil del viajero debe estar completo.';
    END IF;
    IF NEW.fecha_nacimiento IS NOT NULL
       AND (NEW.fecha_nacimiento > CURRENT_DATE
            OR TIMESTAMPDIFF(YEAR, NEW.fecha_nacimiento, CURRENT_DATE) < 18
            OR TIMESTAMPDIFF(YEAR, NEW.fecha_nacimiento, CURRENT_DATE) >= 100) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'El usuario debe tener entre 18 y 99 años.';
    END IF;
END$$
DELIMITER ;

CREATE TABLE IF NOT EXISTS destinos (
    id_destino  INT AUTO_INCREMENT PRIMARY KEY,
    nombre      VARCHAR(100) NOT NULL UNIQUE,
    descripcion VARCHAR(500) NOT NULL,
    ubicacion   VARCHAR(150) NOT NULL,
    costo_base  DECIMAL(12, 2) NOT NULL,
    activo      CHAR(1) NOT NULL DEFAULT 'S',
    CONSTRAINT chk_destino_costo CHECK (costo_base > 0),
    CONSTRAINT chk_destino_activo CHECK (activo IN ('S', 'N'))
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS paquetes (
    id_paquete        INT AUTO_INCREMENT PRIMARY KEY,
    nombre            VARCHAR(120) NOT NULL,
    fecha_inicio      DATE NOT NULL,
    fecha_fin         DATE NOT NULL,
    cupos_disponibles INT NOT NULL,
    costo_total       DECIMAL(12, 2) NOT NULL,
    estado            VARCHAR(30) NOT NULL DEFAULT 'Pendiente de Aprobación',
    motivo_rechazo    VARCHAR(300),
    activo            CHAR(1) NOT NULL DEFAULT 'S',
    CONSTRAINT chk_paquete_fechas CHECK (fecha_fin > fecha_inicio),
    CONSTRAINT chk_paquete_cupos CHECK (cupos_disponibles >= 0),
    CONSTRAINT chk_paquete_costo CHECK (costo_total > 0),
    CONSTRAINT chk_paquete_estado
        CHECK (estado IN ('Pendiente de Aprobación', 'Aprobado', 'Rechazado')),
    CONSTRAINT chk_paquete_activo CHECK (activo IN ('S', 'N')),
    INDEX idx_paquetes_estado (estado, activo)
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS paquete_destino (
    id_paquete INT NOT NULL,
    id_destino INT NOT NULL,
    CONSTRAINT pk_paquete_destino PRIMARY KEY (id_paquete, id_destino),
    CONSTRAINT fk_pd_paquete FOREIGN KEY (id_paquete)
        REFERENCES paquetes (id_paquete) ON DELETE CASCADE,
    CONSTRAINT fk_pd_destino FOREIGN KEY (id_destino)
        REFERENCES destinos (id_destino)
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS reservas (
    id_reserva     INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente     INT NOT NULL,
    id_paquete     INT NOT NULL,
    fecha_emision  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    moneda_usuario CHAR(3) NOT NULL DEFAULT 'CLP',
    monto_local    DECIMAL(12, 2) NOT NULL,
    tasa_usd       DECIMAL(14, 6) NOT NULL DEFAULT 1,
    monto_usd      DECIMAL(12, 2) NOT NULL,
    estado         VARCHAR(20) NOT NULL DEFAULT 'Confirmada',
    CONSTRAINT chk_reserva_moneda CHECK (moneda_usuario REGEXP '^[A-Z]{3}$'),
    CONSTRAINT chk_reserva_monto_local CHECK (monto_local > 0),
    CONSTRAINT chk_reserva_tasa CHECK (tasa_usd > 0),
    CONSTRAINT chk_reserva_monto_usd CHECK (monto_usd > 0),
    CONSTRAINT chk_reserva_estado CHECK (estado IN ('Confirmada', 'Cancelada')),
    CONSTRAINT fk_reserva_cliente FOREIGN KEY (id_cliente)
        REFERENCES usuario (numUsuario),
    CONSTRAINT fk_reserva_paquete FOREIGN KEY (id_paquete)
        REFERENCES paquetes (id_paquete),
    INDEX idx_reservas_cliente (id_cliente),
    INDEX idx_reservas_paquete (id_paquete)
) ENGINE = InnoDB;
