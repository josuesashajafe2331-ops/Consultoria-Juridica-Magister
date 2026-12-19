# Consultoría Jurídica Magister Saraya S.A.C. — Aplicación Web en Python (Flask)

Proyecto migrado desde PHP/MySQL a **Python (Flask + SQLAlchemy)** con soporte dual automático para **SQLite** (desarrollo local) y **PostgreSQL en Neon** (producción en Render).

## Credenciales de Administrador
Ya **no están en el código ni en este archivo**. El administrador se crea al arrancar con las variables de entorno `ADMIN_EMAIL` y `ADMIN_PASSWORD` (contraseña de al menos 10 caracteres).
- **Ruta del Panel:** `/admin`
- Si cambias `ADMIN_PASSWORD` en Render y reinicias el servicio, la contraseña se actualiza.

---

## 1. Ejecución Local (con SQLite automático)

1. Crear y activar entorno virtual:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   ```
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Copia `.env.example` a `.env` y completa `ADMIN_EMAIL` y `ADMIN_PASSWORD` (el `.env` no se sube a GitHub).
4. Ejecutar la aplicación:
   ```bash
   python app.py
   ```
   Si no existe la variable `DATABASE_URL`, el sistema creará automáticamente `instance/magister.db` (SQLite) con todas las tablas, el usuario administrador y los datos iniciales.

---

## 2. Despliegue en GitHub + Neon (PostgreSQL) + Render

1. **Base de datos en Neon (neon.tech):**
   - Crea un proyecto gratuito en Neon.
   - Copia la cadena de conexión (*Connection string*), por ejemplo:
     `postgresql://neondb_owner:xxxx@ep-xxxx.us-east-2.aws.neon.tech/neondb?sslmode=require`
2. **Subir a GitHub:**
   - Inicializa el repositorio y sube toda la carpeta `magister_python` a GitHub (`git init`, `git add .`, `git commit -m "Versión Python Flask"`, `git push`).
3. **Desplegar en Render (render.com):**
   - Crea un nuevo **Web Service** conectado a tu repositorio de GitHub.
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - En **Environment Variables**, agrega:
     - `DATABASE_URL`: pega la URL de conexión de **Neon**.
     - `SECRET_KEY`: escribe una clave secreta larga y aleatoria (obligatoria en Render).
     - `ADMIN_EMAIL`: correo del administrador.
     - `ADMIN_PASSWORD`: contraseña del administrador (mínimo 10 caracteres).
   - Al iniciar, la aplicación detectará PostgreSQL (`DATABASE_URL`), creará las tablas automáticamente en Neon e insertará el usuario administrador y el catálogo inicial.

---

## 3. Sistema de chat (solicitudes y contacto)

- Solo los **usuarios con sesión iniciada** pueden enviar la *Solicitud de Servicio Jurídico* (`/asesoria`) y el formulario de *Contacto* (`/contacto`). Quien no ha iniciado sesión ve un aviso con los botones para entrar o crear cuenta, y vuelve a la misma página después de entrar.
- Cada formulario crea su propio chat: la solicitud va a **Solicitudes de Trámites** y el contacto a **Mensajes de Contacto** en el panel admin.
- El usuario ve el chat en una ventana flotante con dos pestañas (*Solicitud jurídica* y *Contacto*). **Cerrar chat** solo oculta la ventana (se reabre con el botón flotante, también tras recargar la página); **Finalizar chat** termina la conversación.
- El staff (administradores) abre el mismo chat desde **Abrir chat** en el panel, responde, finaliza o reabre la conversación.
- Los mensajes, las nuevas solicitudes y los contadores de "sin leer" se actualizan solos cada 1,5–3 segundos (sin recargar). Funciona con un solo proceso de gunicorn o con varios, sin configuración extra.
- Las tablas nuevas (`conversaciones`, `chat_mensajes`) se crean solas al arrancar; no hace falta migrar la base de datos existente. Los registros antiguos se siguen viendo en el panel, pero sin chat.

## Cumplimiento legal (Perú)

- Datos oficiales de la empresa: `empresa.py` (RUC, domicilio, correos; sobrescribibles por variables de entorno).
- Páginas legales: `/aviso-legal`, `/terminos`, `/privacidad`, `/cookies` (plantillas en `templates/legal/`). Versión de los textos: `VERSION_LEGAL` en `empresa.py`.
- Cookies: banner en `base.html` + `static/js/cookies.js`. Scripts no esenciales se marcan con `type="text/plain" data-consent="analitica|publicidad|externos"`.
- Consentimientos guardados en la tabla `consentimientos`; Libro de Reclamaciones en `reclamos` (código `LRV-AAAA-NNNNNN`).
- Reservas con comprobante: `/reserva`, desactivada por defecto. Active con `PAGOS_ACTIVOS=1` y `PRECIO_CONSULTA=<soles con IGV>`. Integración PSE/OSE en `comprobantes.py` (`COMPROBANTES_PROVEEDOR`).
- Variables opcionales: `ANPD_REGISTRO`, `GA_MEASUREMENT_ID`, `EMPRESA_EMAIL_ARCO`.
