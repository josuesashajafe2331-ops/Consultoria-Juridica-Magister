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
