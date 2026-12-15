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
