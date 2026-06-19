# Plataforma SaaS de Auditoría Documental y Legal con IA

MVP construido con **Python + Flask + MySQL + Bootstrap 5 + JavaScript Fetch API + Google GenAI SDK**.

El sistema permite pegar un texto, seleccionar el tipo de documento y recibir una auditoría automática con:

- Puntaje general.
- Nivel de riesgo.
- Resumen ejecutivo.
- Métricas visuales con JavaScript.
- Hallazgos con tarjetas de colores.
- Recomendaciones.
- Historial guardado en MySQL.
- Modo demo si todavía no tienes API Key de Gemini.

---

## 1. Requisitos

Instala antes:

1. Python 3.9 o superior.
2. MySQL Server o XAMPP con MySQL/MariaDB.
3. Visual Studio Code.
4. Git Bash o terminal de Windows.

---

## 2. Crear la base de datos

En MySQL Workbench, phpMyAdmin o consola MySQL ejecuta:

```sql
CREATE DATABASE IF NOT EXISTS auditoria_ia CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

## 3. Abrir el proyecto en VS Code

```bash
cd auditoria_ia_saas
code .
```

---

## 4. Crear entorno virtual

En Windows:

```bash
py -3 -m venv .venv
.venv\Scripts\activate
```

En macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

## 5. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## 6. Configurar variables de entorno

Copia el archivo de ejemplo:

```bash
copy .env.example .env
```

Si usas Git Bash:

```bash
cp .env.example .env
```

Edita `.env` y ajusta tus datos de MySQL:

```env
DATABASE_URL=mysql+pymysql://root:@localhost/auditoria_ia?charset=utf8mb4
```

Si tu MySQL tiene contraseña, ejemplo:

```env
DATABASE_URL=mysql+pymysql://root:TU_PASSWORD@localhost/auditoria_ia?charset=utf8mb4
```

Para IA real, pega tu API Key:

```env
GEMINI_API_KEY=TU_API_KEY
GEMINI_MODEL=gemini-3.5-flash
```

Si no pones API Key, el proyecto funciona en modo demo.

---

## 7. Crear tablas

```bash
flask --app app init-db
```

Debe aparecer:

```text
Base de datos inicializada correctamente.
```

---

## 8. Ejecutar la aplicación

```bash
flask --app app run --debug
```

Abre en el navegador:

```text
http://127.0.0.1:5000
```

---

## 9. Evidencias sugeridas para entregar

Toma capturas de pantalla de:

1. Carpeta del proyecto abierta en Visual Studio Code.
2. Terminal con `pip install -r requirements.txt`.
3. Terminal con `flask --app app init-db`.
4. MySQL mostrando la base `auditoria_ia` y la tabla `document_audits`.
5. Página web abierta en `http://127.0.0.1:5000`.
6. Texto pegado en el panel izquierdo.
7. Resultado de auditoría en el panel derecho.
8. Historial reciente guardado.

---

## 10. Estructura del proyecto

```text
auditoria_ia_saas/
├── app.py
├── ai_service.py
├── requirements.txt
├── schema.sql
├── .env.example
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── styles.css
    └── js/
        └── app.js
```

---

## 11. Descripción técnica para tu reporte

La plataforma se desarrolló como una aplicación SaaS de auditoría documental con arquitectura cliente-servidor. El backend fue implementado con Flask en Python, exponiendo rutas web y endpoints JSON para procesar solicitudes asíncronas. El frontend utiliza HTML5, Bootstrap 5, CSS personalizado en modo oscuro y JavaScript con Fetch API para enviar textos sin recargar la página. Los resultados de auditoría se presentan mediante tarjetas dinámicas y gráficas dibujadas en Canvas. La persistencia de datos se realiza en MySQL mediante Flask-SQLAlchemy y PyMySQL. Para la inteligencia artificial se integra Google GenAI SDK con Gemini; si no existe API Key, el sistema activa un modo demo basado en reglas locales para permitir pruebas y evidencias.
