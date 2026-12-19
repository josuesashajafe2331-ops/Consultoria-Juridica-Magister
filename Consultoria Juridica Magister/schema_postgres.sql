-- Esquema SQL compatible con PostgreSQL (Neon)
-- Nota: La aplicación Python crea automáticamente estas tablas y los datos iniciales al arrancar.

CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    rol VARCHAR(20) NOT NULL DEFAULT 'cliente',
    creado TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS casos_exitos (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    descripcion TEXT NOT NULL,
    abogado_cargo VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS servicios (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(100) NOT NULL,
    etiqueta VARCHAR(100) NOT NULL,
    resumen VARCHAR(255) NOT NULL,
    descripcion TEXT NOT NULL,
    caracteristicas TEXT NOT NULL,
    orden INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS abogados (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    cargo VARCHAR(100) NOT NULL,
    especialidad VARCHAR(100) NOT NULL,
    descripcion VARCHAR(255) NOT NULL,
    imagen VARCHAR(150) DEFAULT 'DoctorAbogado.png',
    orden INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS tramites (
    id SERIAL PRIMARY KEY,
    categoria VARCHAR(50) NOT NULL,
    titulo VARCHAR(120) NOT NULL,
    descripcion VARCHAR(255) NOT NULL,
    orden INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS solicitudes (
    id SERIAL PRIMARY KEY,
    tramite_id INTEGER NOT NULL REFERENCES tramites(id) ON DELETE CASCADE,
    nombre VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL,
    telefono VARCHAR(30) NOT NULL,
    detalle TEXT NOT NULL,
    usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'Pendiente',
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS mensajes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    telefono VARCHAR(30) NOT NULL,
    servicio VARCHAR(50) NOT NULL,
    preferencia VARCHAR(30),
    mensaje TEXT NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'Pendiente',
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS conversaciones (
    id SERIAL PRIMARY KEY,
    tipo VARCHAR(20) NOT NULL,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    solicitud_id INTEGER REFERENCES solicitudes(id) ON DELETE CASCADE,
    mensaje_id INTEGER REFERENCES mensajes(id) ON DELETE CASCADE,
    estado VARCHAR(20) NOT NULL DEFAULT 'abierto',
    cliente_visto INTEGER NOT NULL DEFAULT 0,
    staff_visto INTEGER NOT NULL DEFAULT 0,
    creado TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_conversaciones_usuario ON conversaciones(usuario_id);

CREATE TABLE IF NOT EXISTS chat_mensajes (
    id SERIAL PRIMARY KEY,
    conversacion_id INTEGER NOT NULL REFERENCES conversaciones(id) ON DELETE CASCADE,
    autor VARCHAR(10) NOT NULL,
    autor_nombre VARCHAR(120) NOT NULL DEFAULT '',
    texto TEXT NOT NULL,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_chat_mensajes_conv ON chat_mensajes(conversacion_id);

-- ====== Cumplimiento legal (consentimientos, Libro de Reclamaciones, reservas/comprobantes) ======
-- Las crea automáticamente db.create_all(); este bloque es solo para quien aplica el SQL a mano.
CREATE TABLE IF NOT EXISTS consentimientos (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    email VARCHAR(150) NOT NULL,
    tipo VARCHAR(20) NOT NULL,
    origen VARCHAR(30) NOT NULL,
    version VARCHAR(20) NOT NULL,
    aceptado BOOLEAN NOT NULL DEFAULT TRUE,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_consentimientos_email ON consentimientos(email);

CREATE TABLE IF NOT EXISTS reclamos (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    anio INTEGER NOT NULL,
    correlativo INTEGER NOT NULL,
    razon_social VARCHAR(150) NOT NULL,
    ruc VARCHAR(11) NOT NULL,
    direccion VARCHAR(250) NOT NULL,
    usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    mensaje_id INTEGER REFERENCES mensajes(id) ON DELETE SET NULL,
    nombre VARCHAR(200) NOT NULL,
    tipo_documento VARCHAR(10) NOT NULL,
    numero_documento VARCHAR(20) NOT NULL,
    domicilio VARCHAR(250) NOT NULL,
    telefono VARCHAR(30) NOT NULL,
    email VARCHAR(150) NOT NULL,
    tipo VARCHAR(10) NOT NULL,
    servicio VARCHAR(120) NOT NULL,
    detalle TEXT NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'Pendiente',
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_reclamo_anio_correlativo UNIQUE (anio, correlativo)
);

CREATE TABLE IF NOT EXISTS reservas (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    concepto VARCHAR(200) NOT NULL,
    moneda VARCHAR(3) NOT NULL DEFAULT 'PEN',
    monto_total NUMERIC(10,2) NOT NULL,
    base_imponible NUMERIC(10,2) NOT NULL,
    igv NUMERIC(10,2) NOT NULL,
    metodo_pago VARCHAR(20) NOT NULL,
    estado_pago VARCHAR(20) NOT NULL DEFAULT 'pendiente',
    pasarela_ref VARCHAR(100),
    comprobante_tipo VARCHAR(10) NOT NULL,
    doc_tipo VARCHAR(10) NOT NULL,
    doc_numero VARCHAR(15) NOT NULL,
    cliente_nombre VARCHAR(200) NOT NULL,
    cliente_domicilio VARCHAR(250),
    comprobante_email VARCHAR(150) NOT NULL,
    comprobante_serie_numero VARCHAR(20),
    comprobante_estado VARCHAR(20) NOT NULL DEFAULT 'pendiente_emision',
    comprobante_ref VARCHAR(100),
    emisor_razon_social VARCHAR(150) NOT NULL,
    emisor_ruc VARCHAR(11) NOT NULL,
    creado TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_reservas_usuario ON reservas(usuario_id);
