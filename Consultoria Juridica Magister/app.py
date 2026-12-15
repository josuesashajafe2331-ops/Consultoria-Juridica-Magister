import os
import re
import secrets
from datetime import datetime
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import areas as catalogo_areas
from models import Abogado, CasoExito, Mensaje, Servicio, Solicitud, Tramite, Usuario, db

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

app = Flask(__name__)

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
                nombre="Administrador Magister",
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
                    abogado_cargo="Dr. Carlos Arana",
                ),
                CasoExito(
                    titulo="Recuperación Patrimonial Empresarial",
                    descripcion="Recuperamos los activos estratégicos de una empresa familiar tras un arbitraje comercial exitoso.",
                    abogado_cargo="Dr. Alfredo Roca",
                ),
                CasoExito(
                    titulo="Blindaje Contractual Corporativo",
                    descripcion="Protección legal integral frente a incumplimientos de proveedores internacionales y saneamiento registral.",
                    abogado_cargo="Dr. Mario Saraya López",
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
                Abogado(nombre="Dr. Carlos Arana", cargo="Abogado Asociado", especialidad="Materia Penal", descripcion="Especialista en litigación oral y defensa penal.", imagen="DR.ARANA.png", orden=1),
                Abogado(nombre="Dr. Giancarlo Mio", cargo="Abogado Asociado", especialidad="Materia Penal", descripcion="Defensa técnica en procesos penales complejos.", imagen="DR.GIANCARLOMIO.png", orden=2),
                Abogado(nombre="Dra. Rosemarie Zea", cargo="Abogada Asociada", especialidad="Materia Civil", descripcion="Especialista en derecho civil, contratos y familia.", imagen="DRA. ROSEMERY.png", orden=3),
                Abogado(nombre="Dr. Rudy Berrocal", cargo="Abogado Asociado", especialidad="Materia Constitucional", descripcion="Especialista en garantías constitucionales y derecho público.", imagen="DR.RUBY BERROCEL.png", orden=4),
                Abogado(nombre="Dr. Alfredo Roca", cargo="Abogado Asociado", especialidad="Empresarial, Concursal y Tributaria", descripcion="Asesor tributarista y corporativo empresarial.", imagen="DR.ALFREDO ROCA.png", orden=5),
                Abogado(nombre="Especialista Corporativo", cargo="Área Corporativa", especialidad="Corporativo - Empresarial", descripcion="Gestión societaria y gobierno corporativo.", imagen="EMPRESARIAL.png", orden=6),
                Abogado(nombre="Dr. Alan Seclén", cargo="Abogado Asociado", especialidad="Civil - Procesalista", descripcion="Litigios civiles y estrategia procesal.", imagen="PROCESALISTA.png", orden=7),
                Abogado(nombre="Dra. Adriana", cargo="Abogada Asociada", especialidad="Notarial - Registral", descripcion="Maestría en derecho notarial y registral.", imagen="ADRIANA.png", orden=8),
                Abogado(nombre="Dr. Javier Valladares", cargo="Abogado Asociado", especialidad="Materia Notarial y Registral", descripcion="Saneamiento de predios y actos notariales.", imagen="DR.JAVIER VALLADARES.png", orden=9),
                Abogado(nombre="Dra. Tatiana", cargo="Abogada Asociada", especialidad="Materia Civil", descripcion="Asesoría en derecho civil y patrimonial.", imagen="ABOGADATATIANA.png", orden=10),
                Abogado(nombre="Bianca", cargo="Practicante Legal", especialidad="Notarial y Registral", descripcion="Apoyo en gestión notarial y trámites registrales.", imagen="DRA.BIANCA.png", orden=11),
                Abogado(nombre="Dr. Carlos Bazán Valladares", cargo="Abogado Asociado", especialidad="Materia Penal", descripcion="Especialista en derecho procesal penal.", imagen="MATERIAPENAL.png", orden=12),
                Abogado(nombre="Dr. Amado Cceya Sevincha", cargo="Abogado Asociado", especialidad="Especialidad Penal", descripcion="Defensa penal y litigación estratégica.", imagen="ESPECIALIDADPENAL.png", orden=13),
                Abogado(nombre="Especialista Constitucional", cargo="Abogado Asociado", especialidad="Materia Constitucional", descripcion="Procesos constitucionales y tutela de derechos.", imagen="CONSTITUCIONALISTA.png", orden=14),
            ]
            db.session.add_all(staff)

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
        sent = request.form.get("_csrf", "")
        expected = session.get("_csrf", "")
        if not expected or not secrets.compare_digest(sent, expected):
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
    }


def get_by_id(model, pk):
    """Busca por id de forma segura (devuelve None si el id es inválido)."""
    return db.session.get(model, pk) if pk else None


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
    return render_template("index.html", pagina="inicio", titulo="Inicio", servicios=servicios, casos=casos)


@app.route("/nosotros")
def nosotros():
    return render_template("nosotros.html", pagina="nosotros", titulo="Nosotros")


@app.route("/abogados")
def abogados():
    staff = Abogado.query.order_by(Abogado.orden, Abogado.id).all()
    return render_template("abogados.html", pagina="abogados", titulo="Abogados", staff=staff)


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
        else:
            nueva = Solicitud(
                tramite_id=tramite_obj.id,
                nombre=val["nombre"],
                email=val["email"],
                telefono=val["telefono"],
                detalle=val["detalle"],
                usuario_id=user["id"] if user else None,
                estado="Pendiente",
            )
            db.session.add(nueva)
            db.session.commit()
            flash("¡Solicitud enviada con éxito! Nos comunicaremos con usted en menos de 24 horas.", "success")
            return redirect(url_for("asesoria") + "#solicitar")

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
        # Viene desde "Consultar este servicio" en /asesoria: se precarga el área
        # y un mensaje base armado en el servidor (nunca se usa texto de la URL).
        area, serv = catalogo_areas.buscar(request.args.get("area"), request.args.get("servicio"))
        if area:
            form_data = {
                "servicio": area["contacto"],
                "mensaje": catalogo_areas.mensaje_consulta(area, serv),
            }
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        email = request.form.get("email", "").strip()
        telefono = request.form.get("telefono", "").strip()
        servicio = request.form.get("servicio", "").strip()
        preferencia = request.form.get("preferencia", "").strip()
        mensaje = request.form.get("mensaje", "").strip()
        privacidad = request.form.get("privacidad")
        form_data = request.form

        if not nombre or not apellido or not email or not telefono or not servicio or not mensaje:
            flash("Por favor, complete todos los campos obligatorios.", "error")
        elif not EMAIL_RE.match(email):
            flash("Por favor, ingrese un correo electrónico válido.", "error")
        elif not PHONE_RE.match(telefono):
            flash("Por favor, ingrese un teléfono válido.", "error")
        elif not privacidad:
            flash("Debe aceptar la política de privacidad para continuar.", "error")
        else:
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
            db.session.commit()
            flash("¡Mensaje enviado con éxito! Nos pondremos en contacto en menos de 24 horas.", "success")
            return redirect(url_for("contacto"))

    return render_template("contacto.html", pagina="contacto", titulo="Contacto", form_data=form_data)


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("usuario"):
        if session["usuario"].get("rol") == "admin":
            return redirect(url_for("admin"))
        return redirect(url_for("index"))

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
            return redirect(url_for("index"))

        flash("Correo o contraseña incorrectos.", "error")

    return render_template("login.html", pagina="login", titulo="Iniciar Sesión", email_val=email_val)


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
        else:
            nuevo_usuario = Usuario(
                nombre=nombre,
                email=email,
                password=generate_password_hash(clave),
                rol="cliente",
            )
            db.session.add(nuevo_usuario)
            db.session.commit()
            flash("Cuenta creada correctamente. Ya puede iniciar sesión.", "success")
            return redirect(url_for("login"))

    return render_template("registro.html", pagina="registro", titulo="Crear Cuenta", form_data=form_data)


@app.route("/logout")
def logout():
    session.pop("usuario", None)
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("index"))


@app.route("/admin", methods=["GET", "POST"])
@admin_required
def admin():
    if request.method == "POST":
        accion = request.form.get("accion")

        if accion == "cambiar_estado_solicitud":
            sol = get_by_id(Solicitud, request.form.get("id", type=int))
            nuevo_estado = request.form.get("nuevo_estado")
            if sol and nuevo_estado in ("Pendiente", "En Proceso", "Atendido"):
                sol.estado = nuevo_estado
                db.session.commit()
                flash("Estado de la solicitud actualizado.", "success")

        elif accion == "eliminar_solicitud":
            sol = get_by_id(Solicitud, request.form.get("id", type=int))
            if sol:
                db.session.delete(sol)
                db.session.commit()
                flash("Solicitud eliminada.", "success")

        elif accion == "cambiar_estado_mensaje":
            msg = get_by_id(Mensaje, request.form.get("id", type=int))
            nuevo_estado = request.form.get("nuevo_estado")
            if msg and nuevo_estado in ("Pendiente", "Atendido"):
                msg.estado = nuevo_estado
                db.session.commit()
                flash("Estado del mensaje actualizado.", "success")

        elif accion == "eliminar_mensaje":
            msg = get_by_id(Mensaje, request.form.get("id", type=int))
            if msg:
                db.session.delete(msg)
                db.session.commit()
                flash("Mensaje eliminado.", "success")

        elif accion == "cambiar_rol":
            u = get_by_id(Usuario, request.form.get("id", type=int))
            nuevo_rol = request.form.get("nuevo_rol")
            if u and u.id == session["usuario"]["id"]:
                flash("No puede cambiar su propio rol.", "error")
            elif u and nuevo_rol in ("cliente", "admin"):
                u.rol = nuevo_rol
                db.session.commit()
                flash(f"Rol de {u.nombre} actualizado a {nuevo_rol}.", "success")

        return redirect(url_for("admin"))

    solicitudes = Solicitud.query.order_by(Solicitud.fecha.desc()).all()
    mensajes = Mensaje.query.order_by(Mensaje.fecha.desc()).all()
    usuarios = Usuario.query.order_by(Usuario.id.desc()).all()

    pendientes = sum(1 for s in solicitudes if s.estado == "Pendiente") + sum(
        1 for m in mensajes if m.estado == "Pendiente"
    )

    return render_template(
        "admin.html",
        titulo="Panel de Control",
        solicitudes=solicitudes,
        mensajes=mensajes,
        usuarios=usuarios,
        pendientes=pendientes,
        total_solicitudes=len(solicitudes) + len(mensajes),
        total_usuarios=len(usuarios),
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=not IS_PRODUCTION)
