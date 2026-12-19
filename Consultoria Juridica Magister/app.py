import os
import re
import secrets
from datetime import datetime
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

import areas as catalogo_areas
import comprobantes
from empresa import EMPRESA, FECHA_LEGAL, VERSION_LEGAL, ruc_valido
from models import (
    Abogado,
    CasoExito,
    ChatMensaje,
    Consentimiento,
    Conversacion,
    Mensaje,
    Reclamo,
    Reserva,
    Servicio,
    Solicitud,
    Tramite,
    Usuario,
    db,
)

load_dotenv()


EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
# El administrador puede usar un usuario sin punto en el dominio (ej. admin@magister).
ADMIN_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+$")
PHONE_RE = re.compile(r"^[0-9+\s()-]{7,}$")


def get_database_uri() -> str:
    """
    Configura automáticamente PostgreSQL (Neon / Render) si existe DATABASE_URL,
    o SQLite local si no se define DATABASE_URL.
    """
    db_url = os.getenv("DATABASE_URL", "").strip()
    if db_url:
        # Render / Heroku a veces entregan postgres:// en lugar de postgresql://
        if db_url.startswith("postgres://"):
            db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
        elif db_url.startswith("postgresql://") and "+psycopg" not in db_url:
            db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)
        return db_url

    os.makedirs("instance", exist_ok=True)
    sqlite_path = os.path.abspath(os.path.join("instance", "magister.db"))
    return f"sqlite:///{sqlite_path}"


# Render define automáticamente la variable RENDER=true en sus servidores.
IS_PRODUCTION = bool(os.getenv("RENDER")) or os.getenv("FLASK_ENV") == "production"

# Reservas con pago y comprobante: apagadas hasta tener precio y medio de cobro definidos.
# Se activan con PAGOS_ACTIVOS=1 y PRECIO_CONSULTA=<monto en soles con IGV incluido>.
try:
    PRECIO_CONSULTA = comprobantes.d2(os.getenv("PRECIO_CONSULTA", "0") or "0")
except Exception:
    PRECIO_CONSULTA = comprobantes.d2(0)
PAGOS_ACTIVOS = os.getenv("PAGOS_ACTIVOS", "").strip().lower() in ("1", "true", "si", "sí") and PRECIO_CONSULTA > 0

app = Flask(__name__)


@app.template_filter("sin_titulo")
def sin_titulo(texto):
    """Quita el 'Dr.' / 'Dra.' del inicio de un nombre (también en datos ya guardados)."""
    return re.sub(r"^\s*(Dra?\.?)\s+", "", texto or "", flags=re.IGNORECASE)


_secret_key = os.getenv("SECRET_KEY", "").strip()
if not _secret_key:
    if IS_PRODUCTION:
        raise RuntimeError("Falta la variable de entorno SECRET_KEY en Render.")
    # Solo desarrollo local: clave aleatoria (las sesiones se reinician al reiniciar el servidor).
    _secret_key = secrets.token_hex(32)

app.config["SECRET_KEY"] = _secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = get_database_uri()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,  # Evita desconexiones en Neon serverless
    "pool_recycle": 300,
}
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = IS_PRODUCTION
app.config["PERMANENT_SESSION_LIFETIME"] = 60 * 60 * 8  # 8 horas

db.init_app(app)


def ensure_admin():
    """
    Crea o sincroniza el administrador usando ADMIN_EMAIL y ADMIN_PASSWORD.
    Las credenciales NO están en el código: se definen en Render > Environment.
    """
    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "")

    if not email or not password:
        app.logger.warning(
            "ADMIN_EMAIL / ADMIN_PASSWORD no están definidos: no se creó ningún administrador."
        )
        return
    if not ADMIN_EMAIL_RE.match(email) or len(password) < 10:
        app.logger.warning(
            "ADMIN_EMAIL inválido o ADMIN_PASSWORD demasiado corta (mínimo 10 caracteres): "
            "no se creó ningún administrador."
        )
        return

    admin_user = Usuario.query.filter_by(email=email).first()
    if not admin_user:
        db.session.add(
            Usuario(
                nombre="Administrador Magister Saraya",
                email=email,
                password=generate_password_hash(password),
                rol="admin",
            )
        )
    else:
        # Si cambias ADMIN_PASSWORD en Render, se actualiza al reiniciar el servicio.
        if not check_password_hash(admin_user.password, password):
            admin_user.password = generate_password_hash(password)
        admin_user.rol = "admin"
    db.session.commit()


def init_db():
    """Crea las tablas e inserta los datos iniciales y el usuario administrador."""
    with app.app_context():
        db.create_all()

        # 1. Usuario Administrador (credenciales solo desde variables de entorno)
        ensure_admin()

        # 2. Casos de éxito iniciales
        if CasoExito.query.count() == 0:
            casos = [
                CasoExito(
                    titulo="Absolución Penal en Caso Complejo",
                    descripcion="Logramos demostrar la inocencia de nuestro cliente tras un largo proceso de investigación fiscal en Lima.",
                    abogado_cargo="Carlos Arana",
                ),
                CasoExito(
                    titulo="Recuperación Patrimonial Empresarial",
                    descripcion="Recuperamos los activos estratégicos de una empresa familiar tras un arbitraje comercial exitoso.",
                    abogado_cargo="Alfredo Roca",
                ),
                CasoExito(
                    titulo="Blindaje Contractual Corporativo",
                    descripcion="Protección legal integral frente a incumplimientos de proveedores internacionales y saneamiento registral.",
                    abogado_cargo="Mario Saraya López",
                ),
            ]
            db.session.add_all(casos)

        # 3. Servicios iniciales
        if Servicio.query.count() == 0:
            servicios = [
                Servicio(
                    titulo="Derecho Constitucional",
                    etiqueta="Garantías y Derechos",
                    resumen="Acciones de Amparo, Habeas Corpus, Habeas Data e Inconstitucionalidad.",
                    descripcion="Defensa especializada de derechos fundamentales ante el Poder Judicial y el Tribunal Constitucional.",
                    caracteristicas="Acción de Habeas Corpus\nHabeas Data\nAcción de Amparo\nAcción de Inconstitucionalidad\nAcción de Incumplimiento",
                    orden=1,
                ),
                Servicio(
                    titulo="Derecho Civil y Familia",
                    etiqueta="Personas y Patrimonio",
                    resumen="Contratos, sucesiones, divorcios, tenencia, alimentos y litigios complejos.",
                    descripcion="Atención integral de conflictos civiles y familiares con rigor técnico y sensibilidad humana.",
                    caracteristicas="Derecho Real y de Familia\nDivorcio o Separación\nTenencia y Custodia del Menor\nPatria Potestad y Alimentos\nSucesiones y Contratos Civiles",
                    orden=2,
                ),
                Servicio(
                    titulo="Derecho Penal",
                    etiqueta="Defensa Técnica",
                    resumen="Defensa especializada en investigaciones fiscales y procesos penales.",
                    descripcion="Representación técnica en delitos contra la administración pública, patrimonio, honor y empresa.",
                    caracteristicas="Delitos de Corrupción de Funcionarios\nDelitos contra el Honor\nDelitos contra la Confianza y Buena Fe en los Negocios\nDelitos contra el Patrimonio\nDelitos contra la Vida, el Cuerpo y la Salud",
                    orden=3,
                ),
                Servicio(
                    titulo="Derecho Laboral",
                    etiqueta="Trabajadores y Empresas",
                    resumen="Pensiones ONP/AFP, beneficios sociales, despidos y conciliación SUNAFIL.",
                    descripcion="Asesoría preventiva y patrocinio en procesos laborales administrativos y judiciales.",
                    caracteristicas="Pensiones ONP y AFP\nPago de Beneficios Sociales\nReincorporación Laboral\nIndemnización por Despido Arbitrario\nConciliación ante SUNAFIL y MTPE",
                    orden=4,
                ),
                Servicio(
                    titulo="Derecho Notarial y Registral",
                    etiqueta="Propiedades y Trámites",
                    resumen="Minutas, sucesión intestada, prescripción adquisitiva y saneamiento SUNARP.",
                    descripcion="Seguridad jurídica en transferencias inmobiliarias, actos societarios y trámites notariales.",
                    caracteristicas="Minutas de Compraventa\nPoderes Nacionales y Consulares\nSucesión Intestada y Testamentos\nPrescripción Adquisitiva Notarial\nActas de Junta de Accionistas",
                    orden=5,
                ),
                Servicio(
                    titulo="Corporativo, Empresarial y Concursal",
                    etiqueta="Empresas y Negocios",
                    resumen="Constitución de empresas, reestructuración patrimonial, INDECOPI y tributario.",
                    descripcion="Acompañamiento legal estratégico para empresas S.A.C., E.I.R.L., consorcios y operaciones comerciales.",
                    caracteristicas="Constitución de Empresas (S.A.C., E.I.R.L.)\nLiquidación y Reestructuración Empresarial\nConcurso de Acreedores ante INDECOPI\nAumento y Reducción de Capital\nAsesoría en Importación y Exportación",
                    orden=6,
                ),
            ]
            db.session.add_all(servicios)

        # 4. Trámites para el formulario de solicitud
        if Tramite.query.count() == 0:
            tramites = [
                Tramite(categoria="Propiedad", titulo="Compraventa de inmuebles", descripcion="Revisión de títulos, minuta y escritura pública con seguridad registral.", orden=1),
                Tramite(categoria="Propiedad", titulo="Saneamiento físico-legal", descripcion="Inscripción en SUNARP, prescripción adquisitiva y rectificación de áreas.", orden=2),
                Tramite(categoria="Familia", titulo="Divorcio y separación", descripcion="Divorcio municipal, notarial o judicial con acuerdos de tenencia y alimentos.", orden=3),
                Tramite(categoria="Familia", titulo="Pensión de alimentos y tenencia", descripcion="Demanda, aumento, reducción o régimen de visitas.", orden=4),
                Tramite(categoria="Sucesiones", titulo="Sucesión intestada y testamentos", descripcion="Declaratoria de herederos e inscripción registral.", orden=5),
                Tramite(categoria="Empresa", titulo="Constitución de empresa (S.A.C. / E.I.R.L.)", descripcion="Minuta, escritura pública, SUNARP y obtención de RUC.", orden=6),
                Tramite(categoria="Penal", titulo="Defensa penal e investigación fiscal", descripcion="Patrocinio técnico en fiscalía y juzgados penales.", orden=7),
                Tramite(categoria="Laboral", titulo="Beneficios sociales y despido", descripcion="Liquidación, reposición laboral y defensa ante SUNAFIL.", orden=8),
            ]
            db.session.add_all(tramites)

        # 5. Staff de abogados
        if Abogado.query.count() == 0:
            staff = [
                Abogado(nombre="Carlos Arana", cargo="Abogado Asociado", especialidad="Especialidad Penal", descripcion="Especialista en litigación oral y defensa penal.", imagen="DR.ARANA.png", orden=1),
                Abogado(nombre="Giancarlo Mio", cargo="Abogado Asociado", especialidad="Especialidad Penal", descripcion="Defensa técnica en procesos penales complejos.", imagen="DR.GIANCARLOMIO.png", orden=2),
                Abogado(nombre="Rosemarie Zea", cargo="Abogada Asociada", especialidad="Especialidad Civil", descripcion="Especialista en derecho civil, contratos y familia.", imagen="DRA. ROSEMERY.png", orden=3),
                Abogado(nombre="Rudy Berrocal", cargo="Abogado Asociado", especialidad="Especialidad Constitucional", descripcion="Especialista en garantías constitucionales y derecho público.", imagen="DR.RUBY BERROCEL.png", orden=4),
                Abogado(nombre="Alfredo Roca", cargo="Abogado Asociado", especialidad="Especialidad Empresarial, Concursal y Tributaria", descripcion="Asesor tributarista y corporativo empresarial.", imagen="DR.ALFREDO ROCA.png", orden=5),
                Abogado(nombre="Especialista Corporativo", cargo="Área Corporativa", especialidad="Especialidad Corporativo - Empresarial", descripcion="Gestión societaria y gobierno corporativo.", imagen="EMPRESARIAL.png", orden=6),
                Abogado(nombre="Alan Secién", cargo="Abogado Asociado", especialidad="Especialidad Civil - Procesalista", descripcion="Litigios civiles y estrategia procesal.", imagen="PROCESALISTA.png", orden=7),
                Abogado(nombre="Adriana", cargo="Abogada Asociada", especialidad="Especialidad Notarial - Registral", descripcion="Maestría en derecho notarial y registral.", imagen="ADRIANA.png", orden=8),
                Abogado(nombre="Javier Valladares", cargo="Abogado Asociado", especialidad="Especialidad Notarial y Registral", descripcion="Saneamiento de predios y actos notariales.", imagen="DR.JAVIER VALLADARES.png", orden=9),
                Abogado(nombre="Tatiana Jimenez Calvi", cargo="Abogada Asociada", especialidad="Especialidad Civil", descripcion="Asesoría en derecho civil y patrimonial.", imagen="ABOGADATATIANA.png", orden=10),
                Abogado(nombre="Carlos Bazán Valladares", cargo="Abogado Asociado", especialidad="Especialidad Penal", descripcion="Especialista en derecho procesal penal.", imagen="MATERIAPENAL.png", orden=12),
                Abogado(nombre="Amado Cceya Sevincha", cargo="Abogado Asociado", especialidad="Especialidad Penal", descripcion="Defensa penal y litigación estratégica.", imagen="ESPECIALIDADPENAL.png", orden=13),
                Abogado(nombre="Especialista Constitucional", cargo="Abogado Asociado", especialidad="Especialidad Constitucional", descripcion="Procesos constitucionales y tutela de derechos.", imagen="CONSTITUCIONALISTA.png", orden=14),
            ]
            db.session.add_all(staff)

        # 5b. Sincroniza bases ya creadas (el bloque anterior solo corre con la tabla vacía)
        # Nombre completo de Tatiana (también en bases ya creadas)
        for ab in Abogado.query.filter(Abogado.nombre.ilike("Tatiana%")).all():
            if ab.nombre.strip() != "Tatiana Jimenéz Calvi":
                ab.nombre = "Tatiana Jimenéz Calvi"
        # Bianca ya no forma parte del staff: se elimina de la base de datos
        for ab in Abogado.query.filter(Abogado.nombre.ilike("%Bianca%")).all():
            db.session.delete(ab)
        if not Abogado.query.filter_by(nombre="Claudia Reyes Sayas").first():
            db.session.add(Abogado(
                nombre="Claudia Reyes Sayas", cargo="Directora de Operaciones",
                especialidad="Especialidad Corporativo, Empresarial y Concursal",
                descripcion="Dirección de operaciones y gestión de casos corporativos y empresariales.",
                imagen="CLAUDIA.jpg", orden=6,
            ))

        # 6. Marca unificada: los mensajes automáticos guardados antes del cambio decían "Magister Abogados".
        ChatMensaje.query.filter(ChatMensaje.autor_nombre.in_(["Magister Abogados", "Magister Abogados S.A.C."])).update(
            {"autor_nombre": EMPRESA["nombre_corto"]}, synchronize_session=False
        )
        ChatMensaje.query.filter(ChatMensaje.texto.like("%Magister Abogados%")).update(
            {"texto": func.replace(ChatMensaje.texto, "Magister Abogados", EMPRESA["nombre_corto"])},
            synchronize_session=False,
        )

        db.session.commit()


# Inicializar base de datos al cargar la aplicación (compatible con Gunicorn en Render)
init_db()


def get_csrf_token() -> str:
    token = session.get("_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf"] = token
    return token


@app.before_request
def csrf_protect():
    """Rechaza cualquier POST que no traiga el token CSRF de la sesión."""
    if request.method == "POST":
        sent = request.form.get("_csrf", "") or request.headers.get("X-CSRF-Token", "")
        expected = session.get("_csrf", "")
        if not expected or not secrets.compare_digest(sent, expected):
            if request.path.startswith("/api/"):
                return jsonify(error="Sesión expirada. Recargue la página."), 400
            flash("El formulario expiró o no es válido. Inténtelo de nuevo.", "error")
            return redirect(request.path)


@app.after_request
def security_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return resp


@app.context_processor
def inject_globals():
    return {
        "usuario_actual": session.get("usuario"),
        "current_year": datetime.now().year,
        "csrf_token": get_csrf_token,
        "empresa": EMPRESA,
        "version_legal": VERSION_LEGAL,
        "fecha_legal": FECHA_LEGAL,
        "pagos_activos": PAGOS_ACTIVOS,
        "ga_id": os.getenv("GA_MEASUREMENT_ID", "").strip(),
    }


def get_by_id(model, pk):
    """Busca por id de forma segura (devuelve None si el id es inválido)."""
    return db.session.get(model, pk) if pk else None


def usuario_en_sesion():
    """Devuelve el Usuario de la base de datos para la sesión actual (o None)."""
    user = session.get("usuario")
    return get_by_id(Usuario, user.get("id")) if user else None


def next_seguro(destino: str, defecto: str) -> str:
    """Solo se permiten rutas internas (evita redirecciones a otros sitios)."""
    if destino and destino.startswith("/") and not destino.startswith("//") and "\\" not in destino:
        return destino
    return defecto


def exigir_login(mensaje: str):
    """Redirige al login recordando a qué página volver."""
    flash(mensaje, "error")
    return redirect(url_for("login", next=request.path))


def registrar_consentimientos(email, usuario_id, origen, privacidad=False, terminos=False, boletin=False):
    """Guarda la prueba de cada casilla marcada (versión del texto legal incluida). No hace commit."""
    for tipo, marcado in (("privacidad", privacidad), ("terminos", terminos), ("boletin", boletin)):
        if marcado:
            db.session.add(Consentimiento(
                usuario_id=usuario_id, email=(email or "").strip().lower()[:150], tipo=tipo,
                origen=origen, version=VERSION_LEGAL, aceptado=True,
            ))


def marcada(nombre: str) -> bool:
    """Una casilla solo cuenta si el navegador la envió marcada (nunca hay casillas premarcadas)."""
    return request.form.get(nombre) in ("1", "on", "true")


def crear_conversacion(tipo, usuario, texto_cliente, saludo_nombre, solicitud=None, mensaje=None):
    """Crea el chat de una solicitud o de un mensaje de contacto, con el primer mensaje y la bienvenida."""
    conv = Conversacion(
        tipo=tipo,
        usuario_id=usuario.id,
        solicitud_id=solicitud.id if solicitud else None,
        mensaje_id=mensaje.id if mensaje else None,
        estado="abierto",
    )
    db.session.add(conv)
    db.session.flush()
    db.session.add(ChatMensaje(conversacion_id=conv.id, autor="cliente", autor_nombre=saludo_nombre, texto=texto_cliente))
    db.session.flush()
    bienvenida = (
        f"¡Hola, {saludo_nombre.split()[0] if saludo_nombre else 'bienvenido'}! Recibimos tu mensaje. "
        "Un asesor de " + EMPRESA["nombre_corto"] + " se unirá a este chat en breve. "
        "Mientras tanto, puedes seguir escribiendo aquí."
    )
    ultimo = ChatMensaje(conversacion_id=conv.id, autor="auto", autor_nombre=EMPRESA["nombre_corto"], texto=bienvenida)
    db.session.add(ultimo)
    db.session.flush()
    conv.cliente_visto = ultimo.id  # el usuario acaba de verlo todo
    return conv


TITULOS_CHAT = {"tramite": "Solicitud jurídica", "contacto": "Contacto"}
MAX_TEXTO_CHAT = 2000


def iso(dt):
    return dt.isoformat() + "Z" if dt else None


def chat_msg_json(m):
    return {"id": m.id, "autor": m.autor, "nombre": m.autor_nombre, "texto": m.texto, "fecha": iso(m.fecha)}


def mensajes_nuevos(conv_id, despues):
    q = ChatMensaje.query.filter(ChatMensaje.conversacion_id == conv_id, ChatMensaje.id > despues)
    return [chat_msg_json(m) for m in q.order_by(ChatMensaje.id).all()]


def no_leidos(conv_ids, lado):
    """Cantidad de mensajes sin leer por conversación. lado: 'cliente' (lee el usuario) o 'staff'."""
    if not conv_ids:
        return {}
    if lado == "cliente":
        autores, visto = ("staff",), Conversacion.cliente_visto
    else:
        autores, visto = ("cliente",), Conversacion.staff_visto
    filas = (
        db.session.query(ChatMensaje.conversacion_id, func.count(ChatMensaje.id))
        .join(Conversacion, Conversacion.id == ChatMensaje.conversacion_id)
        .filter(ChatMensaje.conversacion_id.in_(conv_ids), ChatMensaje.autor.in_(autores), ChatMensaje.id > visto)
        .group_by(ChatMensaje.conversacion_id)
        .all()
    )
    return {cid: n for cid, n in filas}


def marcar_visto(conv, lado):
    ultimo = db.session.query(func.max(ChatMensaje.id)).filter(ChatMensaje.conversacion_id == conv.id).scalar() or 0
    if lado == "cliente" and conv.cliente_visto != ultimo:
        conv.cliente_visto = ultimo
        db.session.commit()
    elif lado == "staff" and conv.staff_visto != ultimo:
        conv.staff_visto = ultimo
        db.session.commit()


def conv_json(conv, sin_leer):
    return {
        "id": conv.id,
        "tipo": conv.tipo,
        "titulo": TITULOS_CHAT.get(conv.tipo, "Chat"),
        "estado": conv.estado,
        "sin_leer": sin_leer,
    }


def conversacion_accesible(conv_id, como=None):
    """
    Devuelve (conv, lado, usuario) si la sesión puede usar ese chat; si no, (None, None, None).
    El dueño del chat escribe como "cliente" (aunque sea administrador). Un administrador escribe
    como "staff" en los chats ajenos, o en cualquiera cuando lo pide el panel (como="staff").
    """
    user = usuario_en_sesion()
    conv = get_by_id(Conversacion, conv_id)
    if not user or not conv:
        return None, None, None
    if user.rol == "admin" and (como == "staff" or conv.usuario_id != user.id):
        return conv, "staff", user
    if conv.usuario_id == user.id:
        return conv, "cliente", user
    return None, None, None


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user = session.get("usuario")
        # Se confirma el rol en la base de datos, no solo en la cookie de sesión.
        db_user = get_by_id(Usuario, user.get("id")) if user else None
        if not db_user or db_user.rol != "admin":
            session.pop("usuario", None)
            flash("Acceso restringido. Inicie sesión con una cuenta de administrador.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated


@app.route("/")
def index():
    servicios = Servicio.query.order_by(Servicio.orden, Servicio.id).all()
    casos = CasoExito.query.order_by(CasoExito.id.desc()).all()
    return render_template("index.html", pagina="inicio", titulo="Inicio", servicios=servicios, casos=casos, areas=catalogo_areas.AREAS)


@app.route("/nosotros")
def nosotros():
    # La sección Nosotros ahora vive en el inicio, debajo de "Trayectoria y Valores".
    return redirect(url_for("index") + "#nosotros")


def _norm(texto):
    import unicodedata
    t = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", t.lower()).strip()


# Orden del staff por especialidad (nombre normalizado: coincide con el inicio del nombre).
GRUPOS_STAFF = [
    ("Especialidad Constitucional", ["rudy berrocal", "especialista constitucional"]),
    ("Especialidad Civil", ["rosemarie zea", "tatiana jimen", "alan sec"]),
    ("Especialidad Penal", ["carlos arana", "giancarlo mio", "carlos bazan", "amado cceya"]),
    ("Especialidad Notarial y Registral", ["adriana", "javier valladares"]),
    ("Especialidad Corporativo, Empresarial y Concursal", ["alfredo roca", "especialista corporativo", "claudia reyes"]),
]


def agrupar_staff(staff):
    usados, grupos = set(), []
    for titulo, claves in GRUPOS_STAFF:
        miembros = []
        for clave in claves:
            for ab in staff:
                if ab.id not in usados and _norm(sin_titulo(ab.nombre)).startswith(clave):
                    miembros.append(ab)
                    usados.add(ab.id)
                    break
        if miembros:
            grupos.append({"titulo": titulo, "abogados": miembros})
    resto = [ab for ab in staff if ab.id not in usados]
    if resto:  # abogados agregados después: no se pierden
        grupos.append({"titulo": "Otros especialistas", "abogados": resto})
    return grupos


@app.route("/abogados")
def abogados():
    staff = Abogado.query.order_by(Abogado.orden, Abogado.id).all()
    return render_template("abogados.html", pagina="abogados", titulo="Abogados", grupos=agrupar_staff(staff))


@app.route("/asesoria", methods=["GET", "POST"])
def asesoria():
    tramites = Tramite.query.order_by(Tramite.orden, Tramite.id).all()
    user = session.get("usuario")
    val = {
        "tramite": 0,
        "nombre": user["nombre"] if user else "",
        "email": user["email"] if user else "",
        "telefono": "",
        "detalle": "",
    }

    if request.method == "POST":
        usuario_db = usuario_en_sesion()
        if not usuario_db:
            return exigir_login("Para enviar una solicitud de servicio jurídico debe iniciar sesión.")
        try:
            val["tramite"] = int(request.form.get("tramite", 0))
        except ValueError:
            val["tramite"] = 0
        val["nombre"] = request.form.get("nombre", "").strip()
        val["email"] = request.form.get("email", "").strip()
        val["telefono"] = request.form.get("telefono", "").strip()
        val["detalle"] = request.form.get("detalle", "").strip()

        tramite_obj = get_by_id(Tramite, val["tramite"])

        if not tramite_obj or not val["nombre"] or not val["email"] or not val["telefono"] or not val["detalle"]:
            flash("Complete todos los campos y seleccione el servicio que necesita.", "error")
        elif not EMAIL_RE.match(val["email"]):
            flash("Ingrese un correo electrónico válido.", "error")
        elif not PHONE_RE.match(val["telefono"]):
            flash("Ingrese un número de teléfono válido.", "error")
        elif not (marcada("privacidad") and marcada("terminos")):
            flash("Debe aceptar la Política de Privacidad y los Términos y Condiciones para enviar la solicitud.", "error")
        else:
            registrar_consentimientos(val["email"], usuario_db.id, "asesoria", privacidad=True, terminos=True, boletin=marcada("boletin"))
            nueva = Solicitud(
                tramite_id=tramite_obj.id,
                nombre=val["nombre"],
                email=val["email"],
                telefono=val["telefono"],
                detalle=val["detalle"],
                usuario_id=usuario_db.id,
                estado="Pendiente",
            )
            db.session.add(nueva)
            db.session.flush()
            texto = f"Solicitud: {tramite_obj.categoria} — {tramite_obj.titulo}\n\n{val['detalle']}"
            crear_conversacion("tramite", usuario_db, texto, val["nombre"], solicitud=nueva)
            db.session.commit()
            return redirect(url_for("asesoria", chat="tramite"))

    return render_template("asesoria.html", pagina="asesoria", titulo="Asesoría", tramites=tramites, val=val, areas=catalogo_areas.AREAS)


@app.route("/asesoramiento")
def asesoramiento():
    return render_template("asesoramiento.html", pagina="asesoramiento", titulo="Asesoramiento Institucional")


@app.route("/ubicacion")
def ubicacion():
    return render_template("ubicacion.html", pagina="ubicacion", titulo="Ubicación")


@app.route("/contacto", methods=["GET", "POST"])
def contacto():
    form_data = {}
    if request.method == "GET":
        actual = session.get("usuario")
        if actual:
            partes = actual["nombre"].split(None, 1)
            form_data = {
                "nombre": partes[0],
                "apellido": partes[1] if len(partes) > 1 else "",
                "email": actual["email"],
            }
        # Viene desde "Consultar este servicio" en /asesoria: se precarga el área
        # y un mensaje base armado en el servidor (nunca se usa texto de la URL).
        area, serv = catalogo_areas.buscar(request.args.get("area"), request.args.get("servicio"))
        if area:
            form_data = {
                **form_data,
                "servicio": area["contacto"],
                "mensaje": catalogo_areas.mensaje_consulta(area, serv),
            }
    if request.method == "POST":
        usuario_db = usuario_en_sesion()
        if not usuario_db:
            return exigir_login("Para enviar un mensaje de contacto debe iniciar sesión.")
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        email = request.form.get("email", "").strip()
        telefono = request.form.get("telefono", "").strip()
        servicio = request.form.get("servicio", "").strip()
        preferencia = request.form.get("preferencia", "").strip()
        mensaje = request.form.get("mensaje", "").strip()
        privacidad = marcada("privacidad")
        form_data = request.form

        if not nombre or not apellido or not email or not telefono or not servicio or not mensaje:
            flash("Por favor, complete todos los campos obligatorios.", "error")
        elif not EMAIL_RE.match(email):
            flash("Por favor, ingrese un correo electrónico válido.", "error")
        elif not PHONE_RE.match(telefono):
            flash("Por favor, ingrese un teléfono válido.", "error")
        elif not privacidad:
            flash("Debe aceptar la Política de Privacidad para continuar.", "error")
        else:
            registrar_consentimientos(email, usuario_db.id, "contacto", privacidad=True, boletin=marcada("boletin"))
            nuevo_msg = Mensaje(
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono,
                servicio=servicio,
                preferencia=preferencia or "No especificada",
                mensaje=mensaje,
                estado="Pendiente",
            )
            db.session.add(nuevo_msg)
            db.session.flush()
            texto = f"Consulta de {servicio}\n\n{mensaje}"
            crear_conversacion("contacto", usuario_db, texto, f"{nombre} {apellido}".strip(), mensaje=nuevo_msg)
            db.session.commit()
            return redirect(url_for("contacto", chat="contacto"))

    return render_template("contacto.html", pagina="contacto", titulo="Contacto", form_data=form_data)


def siguiente_correlativo_reclamo(anio: int) -> int:
    ultimo = db.session.query(func.max(Reclamo.correlativo)).filter(Reclamo.anio == anio).scalar() or 0
    return ultimo + 1


def crear_reclamo(**datos) -> Reclamo:
    """
    Crea la hoja con código correlativo automático (LRV-AAAA-NNNNNN), reiniciado cada año.
    La restricción única (anio, correlativo) evita duplicados si dos personas envían a la vez:
    en ese caso se reintenta con el número siguiente.
    """
    anio = datetime.now().year
    for _ in range(5):
        n = siguiente_correlativo_reclamo(anio)
        reclamo = Reclamo(
            anio=anio, correlativo=n, codigo=f"LRV-{anio}-{n:06d}",
            razon_social=EMPRESA["razon_social"], ruc=EMPRESA["ruc"], direccion=EMPRESA["direccion"],
            **datos,
        )
        try:
            with db.session.begin_nested():
                db.session.add(reclamo)
                db.session.flush()
            return reclamo
        except IntegrityError:
            continue
    raise RuntimeError("No se pudo asignar el código correlativo del reclamo.")


@app.route("/reclamaciones", methods=["GET", "POST"])
def reclamaciones():
    """Libro de Reclamaciones Virtual: solo con sesión iniciada. Genera hoja con código correlativo y llega al chat."""
    user = session.get("usuario")
    form_data = {"nombre": user["nombre"], "email": user["email"]} if user else {}
    opciones = [(a["contacto"], a["titulo"]) for a in catalogo_areas.AREAS]
    if request.method == "POST":
        usuario_db = usuario_en_sesion()
        if not usuario_db:
            return exigir_login("Para usar el libro de reclamaciones debe iniciar sesión.")
        form_data = request.form
        nombre = request.form.get("nombre", "").strip()
        tipo_doc = request.form.get("tipo_documento", "").strip().upper()
        num_doc = re.sub(r"\s", "", request.form.get("numero_documento", ""))
        domicilio = request.form.get("domicilio", "").strip()
        telefono = request.form.get("telefono", "").strip()
        email = request.form.get("email", "").strip()
        area = request.form.get("especialidad", "").strip()
        tipo = request.form.get("tipo", "").strip().lower()
        mensaje = request.form.get("mensaje", "").strip()
        titulo_area = dict(opciones).get(area)

        doc_ok = (tipo_doc == "DNI" and re.fullmatch(r"\d{8}", num_doc)) or \
                 (tipo_doc == "CE" and re.fullmatch(r"[A-Za-z0-9]{6,12}", num_doc)) or \
                 (tipo_doc == "RUC" and ruc_valido(num_doc))

        if not nombre or not telefono or not email or not mensaje or not domicilio or not titulo_area or tipo not in ("queja", "reclamo"):
            flash("Complete todos los campos y elija la especialidad y el tipo de mensaje.", "error")
        elif not doc_ok:
            flash("Ingrese un documento de identidad válido (DNI de 8 dígitos, Carné de Extranjería o RUC).", "error")
        elif not EMAIL_RE.match(email):
            flash("Ingrese un correo electrónico válido.", "error")
        elif not PHONE_RE.match(telefono):
            flash("Ingrese un teléfono válido.", "error")
        elif not request.form.get("acepto"):
            flash("Debe aceptar la declaración para continuar.", "error")
        elif len(mensaje) > 2000:
            flash("El mensaje no puede superar 2000 caracteres.", "error")
        else:
            etiqueta = tipo.capitalize()
            partes = nombre.split(None, 1)
            reclamo = crear_reclamo(
                usuario_id=usuario_db.id, nombre=nombre[:200], tipo_documento=tipo_doc, numero_documento=num_doc.upper(),
                domicilio=domicilio[:250], telefono=telefono, email=email, tipo=tipo,
                servicio=titulo_area[:120], detalle=mensaje,
            )
            registrar_consentimientos(email, usuario_db.id, "reclamaciones", privacidad=True)
            encabezado = f"LIBRO DE RECLAMACIONES — Hoja N.º {reclamo.codigo} — {etiqueta}"
            nuevo = Mensaje(
                nombre=partes[0][:100],
                apellido=(partes[1] if len(partes) > 1 else "")[:100],
                email=email,
                telefono=telefono,
                servicio=f"{etiqueta} · {area}"[:50],
                preferencia="Libro de reclamaciones",
                mensaje=(f"{encabezado}\nEspecialidad: {titulo_area}\n"
                         f"Documento: {tipo_doc} {num_doc.upper()} · Domicilio: {domicilio}\n\n{mensaje}"),
                estado="Pendiente",
            )
            db.session.add(nuevo)
            db.session.flush()
            reclamo.mensaje_id = nuevo.id
            texto = f"{encabezado} ({titulo_area})\n\n{mensaje}"
            crear_conversacion("contacto", usuario_db, texto, nombre, mensaje=nuevo)
            db.session.commit()
            flash(f"Su {tipo} fue registrado con el código {reclamo.codigo}. Consérvelo para su seguimiento.", "success")
            return redirect(url_for("reclamaciones", chat="contacto"))

    return render_template("reclamaciones.html", pagina="reclamaciones", titulo="Libro de reclamaciones", form_data=form_data, opciones=opciones)


# ---------------------------------------------------------------------------------------------
# Páginas legales
# ---------------------------------------------------------------------------------------------
PAGINAS_LEGALES = {
    "aviso-legal": ("Aviso Legal", "legal/aviso_legal.html"),
    "terminos": ("Términos y Condiciones", "legal/terminos.html"),
    "privacidad": ("Política de Privacidad", "legal/privacidad.html"),
    "cookies": ("Política de Cookies", "legal/cookies.html"),
}


def _pagina_legal(slug):
    titulo, plantilla = PAGINAS_LEGALES[slug]
    return render_template("legal_pagina.html", pagina="legal", titulo=titulo, contenido=plantilla, slug=slug, paginas=PAGINAS_LEGALES)


@app.route("/aviso-legal")
def aviso_legal():
    return _pagina_legal("aviso-legal")


@app.route("/terminos")
def terminos():
    return _pagina_legal("terminos")


@app.route("/privacidad")
def privacidad():
    return _pagina_legal("privacidad")


@app.route("/cookies")
def cookies():
    return _pagina_legal("cookies")


# ---------------------------------------------------------------------------------------------
# Reserva de consulta online con comprobante electrónico (apagada hasta definir precio y cobro)
# ---------------------------------------------------------------------------------------------
@app.route("/reserva", methods=["GET", "POST"])
def reserva():
    if not PAGOS_ACTIVOS:
        flash("La reserva con pago en línea aún no está habilitada. Envíenos su consulta y le atenderemos.", "error")
        return redirect(url_for("contacto"))

    user = session.get("usuario")
    desglose = comprobantes.desglosar_igv(PRECIO_CONSULTA)
    form_data = {"comprobante_email": user["email"], "boleta_nombre": user["nombre"]} if user else {}

    if request.method == "POST":
        usuario_db = usuario_en_sesion()
        if not usuario_db:
            return exigir_login("Para reservar una consulta debe iniciar sesión.")
        form_data = request.form
        metodo = request.form.get("metodo_pago", "")
        datos, error = comprobantes.validar_datos_comprobante(request.form, PRECIO_CONSULTA)
        if metodo not in comprobantes.METODOS_PAGO:
            flash("Seleccione un medio de pago.", "error")
        elif error:
            flash(error, "error")
        elif not (marcada("privacidad") and marcada("terminos")):
            flash("Debe aceptar la Política de Privacidad y los Términos y Condiciones para reservar.", "error")
        else:
            registrar_consentimientos(datos["email"], usuario_db.id, "reserva", privacidad=True, terminos=True, boletin=marcada("boletin"))
            r = Reserva(
                usuario_id=usuario_db.id, concepto="Consulta jurídica online (orientación preliminar)",
                monto_total=desglose["total"], base_imponible=desglose["base"], igv=desglose["igv"],
                metodo_pago=metodo, comprobante_tipo=datos["tipo"], doc_tipo=datos["doc_tipo"],
                doc_numero=datos["doc_numero"], cliente_nombre=datos["nombre"], cliente_domicilio=datos["domicilio"],
                comprobante_email=datos["email"], emisor_razon_social=EMPRESA["razon_social"], emisor_ruc=EMPRESA["ruc"],
            )
            db.session.add(r)
            db.session.commit()
            # HOOK: cuando el pago se confirme (webhook de la pasarela o validación manual de Yape/Plin/transferencia)
            # llame a comprobantes.emitir_comprobante(r) y comprobantes.enviar_comprobante(r).
            flash(f"Reserva N.º {r.id} registrada. Le confirmaremos el pago y le enviaremos su "
                  f"{comprobantes.TIPOS_COMPROBANTE[datos['tipo']].lower()} a {datos['email']}.", "success")
            return redirect(url_for("reserva"))

    return render_template(
        "reserva.html", pagina="reserva", titulo="Reserva de consulta", form_data=form_data,
        precio=PRECIO_CONSULTA, desglose=desglose, fmt=comprobantes.formato_soles,
        umbral=comprobantes.UMBRAL_BOLETA_IDENTIFICADA, metodos=comprobantes.METODOS_PAGO,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    destino = next_seguro(request.values.get("next", ""), "")
    if session.get("usuario"):
        if session["usuario"].get("rol") == "admin":
            return redirect(url_for("admin"))
        return redirect(destino or url_for("index"))

    email_val = ""
    if request.method == "POST":
        email_val = request.form.get("email", "").strip().lower()
        clave = request.form.get("password", "")

        user = Usuario.query.filter_by(email=email_val).first()
        if user and check_password_hash(user.password, clave):
            session.clear()  # evita fijación de sesión
            session.permanent = True
            session["usuario"] = {
                "id": user.id,
                "nombre": user.nombre,
                "email": user.email,
                "rol": user.rol,
            }
            if user.rol == "admin":
                return redirect(url_for("admin"))
            flash(f"Bienvenido, {user.nombre}.", "success")
            return redirect(destino or url_for("index"))

        flash("Correo o contraseña incorrectos.", "error")

    return render_template("login.html", pagina="login", titulo="Iniciar Sesión", email_val=email_val, next_url=destino)


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if session.get("usuario"):
        return redirect(url_for("index"))

    form_data = {}
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip().lower()
        clave = request.form.get("password", "")
        clave2 = request.form.get("password2", "")
        form_data = request.form

        if not nombre or not email or not clave:
            flash("Complete todos los campos obligatorios.", "error")
        elif not EMAIL_RE.match(email):
            flash("Ingrese un correo electrónico válido.", "error")
        elif len(clave) < 8:
            flash("La contraseña debe tener al menos 8 caracteres.", "error")
        elif clave != clave2:
            flash("Las contraseñas no coinciden.", "error")
        elif Usuario.query.filter_by(email=email).first():
            flash("Ese correo electrónico ya se encuentra registrado.", "error")
        elif not (marcada("privacidad") and marcada("terminos")):
            flash("Debe aceptar la Política de Privacidad y los Términos y Condiciones para crear su cuenta.", "error")
        else:
            nuevo_usuario = Usuario(
                nombre=nombre,
                email=email,
                password=generate_password_hash(clave),
                rol="cliente",
            )
            db.session.add(nuevo_usuario)
            db.session.flush()
            registrar_consentimientos(email, nuevo_usuario.id, "registro", privacidad=True, terminos=True, boletin=marcada("boletin"))
            db.session.commit()
            flash("Cuenta creada correctamente. Ya puede iniciar sesión.", "success")
            return redirect(url_for("login"))

    return render_template("registro.html", pagina="registro", titulo="Crear Cuenta", form_data=form_data)


@app.route("/logout")
def logout():
    session.pop("usuario", None)
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin():
    return render_template("admin.html", titulo="Panel de Control", datos=datos_admin())


def datos_admin():
    """Listas de solicitudes y mensajes de contacto con su chat y mensajes sin leer."""
    solicitudes = Solicitud.query.order_by(Solicitud.fecha.desc()).all()
    mensajes = Mensaje.query.order_by(Mensaje.fecha.desc()).all()
    convs = Conversacion.query.all()
    por_solicitud = {c.solicitud_id: c for c in convs if c.solicitud_id}
    por_mensaje = {c.mensaje_id: c for c in convs if c.mensaje_id}
    pendientes_chat = no_leidos([c.id for c in convs], "staff")

    def chat_de(c):
        return {"id": c.id, "estado": c.estado, "sin_leer": pendientes_chat.get(c.id, 0)} if c else None

    return {
        "solicitudes": [
            {
                "id": s.id,
                "fecha": iso(s.fecha),
                "nombre": s.nombre,
                "email": s.email,
                "telefono": s.telefono,
                "tramite": f"{s.tramite.categoria} — {s.tramite.titulo}",
                "detalle": s.detalle,
                "estado": s.estado,
                "chat": chat_de(por_solicitud.get(s.id)),
            }
            for s in solicitudes
        ],
        "mensajes": [
            {
                "id": m.id,
                "fecha": iso(m.fecha),
                "nombre": f"{m.nombre} {m.apellido}".strip(),
                "email": m.email,
                "telefono": m.telefono,
                "preferencia": m.preferencia,
                "servicio": m.servicio,
                "mensaje": m.mensaje,
                "estado": m.estado,
                "chat": chat_de(por_mensaje.get(m.id)),
            }
            for m in mensajes
        ],
        "pendientes": sum(1 for s in solicitudes if s.estado == "Pendiente")
        + sum(1 for m in mensajes if m.estado == "Pendiente"),
        "total": len(solicitudes) + len(mensajes),
        "sin_leer": sum(pendientes_chat.values()),
    }


# ---------------------------------------------------------------------------
# API del chat (el navegador consulta cada pocos segundos; no hace falta recargar)
# ---------------------------------------------------------------------------
@app.route("/api/admin/sync")
@admin_required
def api_admin_sync():
    conv = get_by_id(Conversacion, request.args.get("conv", type=int))
    if conv and request.args.get("visto") == "1":
        marcar_visto(conv, "staff")  # antes de contar, para que el contador ya salga actualizado
    datos = datos_admin()
    if conv:
        despues = request.args.get("after", 0, type=int)
        datos["chat"] = {"id": conv.id, "estado": conv.estado, "mensajes": mensajes_nuevos(conv.id, despues)}
    return jsonify(datos)


@app.route("/api/admin/<tipo>/<int:item_id>/estado", methods=["POST"])
@admin_required
def api_admin_estado(tipo, item_id):
    nuevo = (request.get_json(silent=True) or {}).get("estado")
    if tipo == "solicitud":
        obj, validos = get_by_id(Solicitud, item_id), ("Pendiente", "En Proceso", "Atendido")
    elif tipo == "mensaje":
        obj, validos = get_by_id(Mensaje, item_id), ("Pendiente", "Atendido")
    else:
        return jsonify(error="Tipo inválido"), 400
    if not obj or nuevo not in validos:
        return jsonify(error="Datos inválidos"), 400
    obj.estado = nuevo
    db.session.commit()
    return jsonify(ok=True)


@app.route("/api/admin/<tipo>/<int:item_id>/eliminar", methods=["POST"])
@admin_required
def api_admin_eliminar(tipo, item_id):
    if tipo == "solicitud":
        obj, campo = get_by_id(Solicitud, item_id), Conversacion.solicitud_id
    elif tipo == "mensaje":
        obj, campo = get_by_id(Mensaje, item_id), Conversacion.mensaje_id
    else:
        return jsonify(error="Tipo inválido"), 400
    if not obj:
        return jsonify(error="No existe"), 404
    # Se borra el chat a mano (SQLite no aplica ON DELETE CASCADE por defecto).
    for conv in Conversacion.query.filter(campo == item_id).all():
        ChatMensaje.query.filter_by(conversacion_id=conv.id).delete()
        db.session.delete(conv)
    db.session.delete(obj)
    db.session.commit()
    return jsonify(ok=True)


@app.route("/api/chat/sync")
def api_chat_sync():
    """Chats del usuario (uno por tipo) y, si se pide, los mensajes nuevos de uno de ellos."""
    user = usuario_en_sesion()
    if not user:
        return jsonify(error="No autenticado"), 401
    chats = []
    for tipo in ("tramite", "contacto"):
        conv = (
            Conversacion.query.filter_by(usuario_id=user.id, tipo=tipo).order_by(Conversacion.id.desc()).first()
        )
        if conv:
            chats.append(conv)

    conv_id = request.args.get("conv", type=int)
    conv = next((c for c in chats if c.id == conv_id), None)
    if conv and request.args.get("visto") == "1":
        marcar_visto(conv, "cliente")  # antes de contar, para que el contador ya salga actualizado

    sin_leer = no_leidos([c.id for c in chats], "cliente")
    resp = {"chats": [conv_json(c, sin_leer.get(c.id, 0)) for c in chats]}
    if conv:
        despues = request.args.get("after", 0, type=int)
        resp["chat"] = {"id": conv.id, "estado": conv.estado, "mensajes": mensajes_nuevos(conv.id, despues)}
    return jsonify(resp)


@app.route("/api/chat/<int:conv_id>/enviar", methods=["POST"])
def api_chat_enviar(conv_id):
    conv, lado, user = conversacion_accesible(conv_id, (request.get_json(silent=True) or {}).get("como"))
    if not conv:
        return jsonify(error="Chat no disponible"), 404
    if conv.estado != "abierto":
        return jsonify(error="Este chat está finalizado."), 409
    texto = ((request.get_json(silent=True) or {}).get("texto") or "").strip()
    if not texto:
        return jsonify(error="Escriba un mensaje."), 400
    if len(texto) > MAX_TEXTO_CHAT:
        return jsonify(error=f"El mensaje no puede superar {MAX_TEXTO_CHAT} caracteres."), 400
    nombre = EMPRESA["nombre_corto"] if lado == "staff" else user.nombre
    msg = ChatMensaje(conversacion_id=conv.id, autor="staff" if lado == "staff" else "cliente", autor_nombre=nombre, texto=texto)
    db.session.add(msg)
    db.session.flush()
    # Quien escribe ya vio todo lo anterior.
    if lado == "staff":
        conv.staff_visto = msg.id
    else:
        conv.cliente_visto = msg.id
    db.session.commit()
    return jsonify(mensaje=chat_msg_json(msg))


@app.route("/api/chat/<int:conv_id>/estado", methods=["POST"])
def api_chat_estado(conv_id):
    conv, lado, _ = conversacion_accesible(conv_id, (request.get_json(silent=True) or {}).get("como"))
    if not conv:
        return jsonify(error="Chat no disponible"), 404
    nuevo = (request.get_json(silent=True) or {}).get("estado")
    if nuevo not in ("abierto", "cerrado"):
        return jsonify(error="Estado inválido"), 400
    if nuevo == "abierto" and lado != "staff":
        return jsonify(error="Solo el staff puede reabrir un chat."), 403
    if conv.estado != nuevo:
        conv.estado = nuevo
        aviso = (
            "El chat fue finalizado. Si necesita algo más, envíe una nueva solicitud."
            if nuevo == "cerrado"
            else "El chat fue reabierto por un asesor."
        )
        db.session.add(ChatMensaje(conversacion_id=conv.id, autor="auto", autor_nombre=EMPRESA["nombre_corto"], texto=aviso))
        db.session.commit()
    return jsonify(ok=True, estado=conv.estado)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=not IS_PRODUCTION)
