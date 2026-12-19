from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default="cliente")
    creado = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class CasoExito(db.Model):
    __tablename__ = "casos_exitos"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    abogado_cargo = db.Column(db.String(100), nullable=False)


class Servicio(db.Model):
    __tablename__ = "servicios"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    etiqueta = db.Column(db.String(100), nullable=False)
    resumen = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    caracteristicas = db.Column(db.Text, nullable=False)
    orden = db.Column(db.Integer, nullable=False, default=0)


class Abogado(db.Model):
    __tablename__ = "abogados"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    cargo = db.Column(db.String(100), nullable=False)
    especialidad = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(255), nullable=False)
    imagen = db.Column(db.String(150), nullable=True, default="DoctorAbogado.png")
    orden = db.Column(db.Integer, nullable=False, default=0)


class Tramite(db.Model):
    __tablename__ = "tramites"

    id = db.Column(db.Integer, primary_key=True)
    categoria = db.Column(db.String(50), nullable=False)
    titulo = db.Column(db.String(120), nullable=False)
    descripcion = db.Column(db.String(255), nullable=False)
    orden = db.Column(db.Integer, nullable=False, default=0)

    solicitudes = db.relationship("Solicitud", backref="tramite", lazy=True)


class Solicitud(db.Model):
    __tablename__ = "solicitudes"

    id = db.Column(db.Integer, primary_key=True)
    tramite_id = db.Column(db.Integer, db.ForeignKey("tramites.id", ondelete="CASCADE"), nullable=False)
    nombre = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    telefono = db.Column(db.String(30), nullable=False)
    detalle = db.Column(db.Text, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    estado = db.Column(db.String(20), nullable=False, default="Pendiente")
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class Mensaje(db.Model):
    __tablename__ = "mensajes"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    telefono = db.Column(db.String(30), nullable=False)
    servicio = db.Column(db.String(50), nullable=False)
    preferencia = db.Column(db.String(30), nullable=True)
    mensaje = db.Column(db.Text, nullable=False)
    estado = db.Column(db.String(20), nullable=False, default="Pendiente")
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class Conversacion(db.Model):
    """
    Chat entre un usuario con sesión iniciada y el staff.
    Cada conversación está ligada a una Solicitud de trámite (tipo "tramite")
    o a un Mensaje de contacto (tipo "contacto"). Se guarda en una tabla nueva,
    así las bases de datos ya creadas no necesitan ninguna migración.
    """
    __tablename__ = "conversaciones"

    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(20), nullable=False, index=True)  # "tramite" | "contacto"
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    solicitud_id = db.Column(db.Integer, db.ForeignKey("solicitudes.id", ondelete="CASCADE"), nullable=True, index=True)
    mensaje_id = db.Column(db.Integer, db.ForeignKey("mensajes.id", ondelete="CASCADE"), nullable=True, index=True)
    estado = db.Column(db.String(20), nullable=False, default="abierto")  # "abierto" | "cerrado"
    cliente_visto = db.Column(db.Integer, nullable=False, default=0)  # último ChatMensaje.id visto por el usuario
    staff_visto = db.Column(db.Integer, nullable=False, default=0)    # último ChatMensaje.id visto por el staff
    creado = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class ChatMensaje(db.Model):
    __tablename__ = "chat_mensajes"

    id = db.Column(db.Integer, primary_key=True)
    conversacion_id = db.Column(db.Integer, db.ForeignKey("conversaciones.id", ondelete="CASCADE"), nullable=False, index=True)
    autor = db.Column(db.String(10), nullable=False)  # "cliente" | "staff" | "auto"
    autor_nombre = db.Column(db.String(120), nullable=False, default="")
    texto = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class Consentimiento(db.Model):
    """
    Prueba de cada consentimiento dado en formularios, registro y reservas (Ley 29733).
    Se guarda en una tabla nueva: las bases ya creadas no necesitan migración.
    tipo: "privacidad" | "terminos" | "boletin"
    """
    __tablename__ = "consentimientos"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True, index=True)
    email = db.Column(db.String(150), nullable=False, index=True)
    tipo = db.Column(db.String(20), nullable=False)
    origen = db.Column(db.String(30), nullable=False)  # registro | contacto | asesoria | reclamaciones | reserva
    version = db.Column(db.String(20), nullable=False)
    aceptado = db.Column(db.Boolean, nullable=False, default=True)
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class Reclamo(db.Model):
    """Hoja del Libro de Reclamaciones Virtual, con código correlativo automático."""
    __tablename__ = "reclamos"
    __table_args__ = (db.UniqueConstraint("anio", "correlativo", name="uq_reclamo_anio_correlativo"),)

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(30), unique=True, nullable=False)  # LRV-2026-000001
    anio = db.Column(db.Integer, nullable=False)
    correlativo = db.Column(db.Integer, nullable=False)
    # Datos del proveedor (se congelan en cada hoja)
    razon_social = db.Column(db.String(150), nullable=False)
    ruc = db.Column(db.String(11), nullable=False)
    direccion = db.Column(db.String(250), nullable=False)
    # Datos del consumidor
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    mensaje_id = db.Column(db.Integer, db.ForeignKey("mensajes.id", ondelete="SET NULL"), nullable=True)
    nombre = db.Column(db.String(200), nullable=False)
    tipo_documento = db.Column(db.String(10), nullable=False)
    numero_documento = db.Column(db.String(20), nullable=False)
    domicilio = db.Column(db.String(250), nullable=False)
    telefono = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    # Contenido
    tipo = db.Column(db.String(10), nullable=False)  # queja | reclamo
    servicio = db.Column(db.String(120), nullable=False)
    detalle = db.Column(db.Text, nullable=False)
    estado = db.Column(db.String(20), nullable=False, default="Pendiente")
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class Reserva(db.Model):
    """
    Reserva / pago de una consulta online con su comprobante electrónico.
    Los montos incluyen IGV (18 %). El comprobante queda 'pendiente_emision' hasta conectar un PSE/OSE.
    """
    __tablename__ = "reservas"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True, index=True)
    concepto = db.Column(db.String(200), nullable=False)
    moneda = db.Column(db.String(3), nullable=False, default="PEN")
    monto_total = db.Column(db.Numeric(10, 2), nullable=False)   # con IGV
    base_imponible = db.Column(db.Numeric(10, 2), nullable=False)
    igv = db.Column(db.Numeric(10, 2), nullable=False)
    metodo_pago = db.Column(db.String(20), nullable=False)
    estado_pago = db.Column(db.String(20), nullable=False, default="pendiente")  # pendiente | pagado | anulado
    pasarela_ref = db.Column(db.String(100), nullable=True)
    # Comprobante
    comprobante_tipo = db.Column(db.String(10), nullable=False)  # boleta | factura
    doc_tipo = db.Column(db.String(10), nullable=False)          # DNI | RUC | SIN DOC
    doc_numero = db.Column(db.String(15), nullable=False)
    cliente_nombre = db.Column(db.String(200), nullable=False)
    cliente_domicilio = db.Column(db.String(250), nullable=True)
    comprobante_email = db.Column(db.String(150), nullable=False)
    comprobante_serie_numero = db.Column(db.String(20), nullable=True)
    comprobante_estado = db.Column(db.String(20), nullable=False, default="pendiente_emision")
    comprobante_ref = db.Column(db.String(100), nullable=True)
    # Datos del emisor congelados
    emisor_razon_social = db.Column(db.String(150), nullable=False)
    emisor_ruc = db.Column(db.String(11), nullable=False)
    creado = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
