# 🔐 AccessPro — Sistema de Control de Accesos

[![CI/CD](https://github.com/TU_USUARIO/accesspro/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/TU_USUARIO/accesspro/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)](https://postgresql.org)

Sistema profesional de control de accesos físicos con soporte para lectores **NFC/RFID**, **biometría**, **reconocimiento facial** y **Bluetooth BLE**.

---

## 📋 Índice

- [Características](#-características)
- [Requisitos](#-requisitos)
- [Ejecución Local con Docker](#-ejecución-local-con-docker)
- [Despliegue en Producción](#-despliegue-en-producción)
- [Subir a GitHub](#-subir-a-github)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [API Reference](#-api-reference)
- [Integración de Dispositivos](#-integración-de-dispositivos)
- [Comandos Útiles](#-comandos-útiles)

---

## ✨ Características

| Módulo | Descripción |
|--------|-------------|
| 🔐 **Autenticación JWT** | Login seguro con tokens de 8h, refresh implícito |
| 👥 **Roles** | Admin · Supervisor · Operador con permisos granulares |
| 📋 **Accesos** | CRUD completo con filtros, paginación y exportación CSV |
| 💳 **NFC/RFID** | Endpoint `/api/nfc/read` listo para ESP32 y lectores industriales |
| 📡 **Dispositivos** | Gestión de lectores con API key propia por dispositivo |
| 🔍 **Auditoría** | Log inmutable de cada acción con IP y timestamp |
| 📊 **Dashboard** | Estadísticas en tiempo real y feed de eventos |
| 🐳 **Docker** | Compose para desarrollo y producción, multi-stage build |
| 🔒 **HTTPS** | Nginx + Let's Encrypt con renovación automática |
| 🤖 **CI/CD** | GitHub Actions: lint → build → deploy automático |

---

## 🛠 Requisitos

### Para desarrollo local
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) ≥ 24.x
- Docker Compose v2 (incluido en Docker Desktop)
- Git

### Para producción (servidor)
- Ubuntu 22.04 LTS / Debian 12 (recomendado)
- Docker + Docker Compose instalados
- Dominio propio apuntando al servidor
- Puerto 80 y 443 abiertos en el firewall

---

## 🚀 Ejecución Local con Docker

### 1. Clonar el repositorio

```bash
git clone https://github.com/Diel4463/Accesspro.git
cd Accesspro
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
```

El archivo `.env` por defecto funciona sin modificaciones para desarrollo local.
Opcionalmente edita `FIRST_ADMIN_EMAIL` y `FIRST_ADMIN_PASSWORD` si quieres credenciales distintas.

### 3. Levantar todos los servicios

```bash
docker compose up -d
```

Docker descargará las imágenes, construirá el backend y levantará:

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| `nginx` | **80** | Frontend + proxy a la API |
| `backend` | 8000 | FastAPI (accesible via Nginx) |
| `db` | 5432 | PostgreSQL 16 |
| `redis` | 6379 | Redis 7 |

### 4. Verificar que todo funciona

```bash
# Ver estado de los contenedores
docker compose ps

# Ver logs en tiempo real
docker compose logs -f backend
```

### 5. Abrir el sistema

| URL | Descripción |
|-----|-------------|
| http://localhost | 🌐 Interfaz web principal |
| http://localhost/api/docs | 📚 Documentación API (Swagger UI) |
| http://localhost/api/redoc | 📘 Documentación API (ReDoc) |
| http://localhost/api/health | 💚 Health check |

### 6. Credenciales iniciales

```
Email:    admin@accesspro.com
Password: Admin@2024!
```

> ⚠️ Cambia la contraseña en tu primer inicio de sesión desde **Mi Perfil**.

### 7. Detener el sistema

```bash
docker compose down          # Detiene contenedores (conserva datos)
docker compose down -v       # Detiene y BORRA todos los datos
```

---

## 🌐 Despliegue en Producción

### Paso 1 — Preparar el servidor

Conéctate a tu servidor (VPS, servidor dedicado, etc.):

```bash
ssh usuario@IP_DEL_SERVIDOR
```

Instala Docker si no está instalado:

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
newgrp docker

# Verificar instalación
docker --version
docker compose version
```

### Paso 2 — Clonar el repositorio en el servidor

```bash
sudo mkdir -p /opt/accesspro
sudo chown $USER:$USER /opt/accesspro
cd /opt/accesspro

git clone https://github.com/TU_USUARIO/accesspro.git .
```

### Paso 3 — Configurar variables de producción

```bash
cp .env.prod.example .env.prod
nano .env.prod
```

Edita **obligatoriamente** estos valores:

```env
# Contraseñas seguras (mínimo 32 caracteres)
POSTGRES_PASSWORD=contraseña_muy_segura_aqui

# JWT — genera con: openssl rand -hex 32
SECRET_KEY=pega_aqui_la_clave_generada

# Dominio
DOMAIN=tudominio.com
SSL_EMAIL=tu@email.com

# Admin inicial
FIRST_ADMIN_EMAIL=admin@tuempresa.com
FIRST_ADMIN_PASSWORD=Contraseña_Inicial_2024!
```

Genera la clave secreta:
```bash
openssl rand -hex 32
```

### Paso 4 — Configurar DNS

En tu proveedor de dominio, crea registros **A** apuntando a la IP de tu servidor:

```
A    @              →  IP_DEL_SERVIDOR
A    www            →  IP_DEL_SERVIDOR
```

Espera 5-30 minutos para que los DNS propaguen.

### Paso 5 — Obtener certificado SSL (Let's Encrypt)

```bash
# Levantar solo nginx primero (sin SSL)
docker compose -f docker-compose.prod.yml up -d db redis backend nginx

# Obtener certificado
docker compose -f docker-compose.prod.yml --profile ssl up certbot
```

### Paso 6 — Levantar en producción

```bash
docker compose -f docker-compose.prod.yml up -d
```

### Paso 7 — Verificar

```bash
# Salud de la API
curl https://tudominio.com/api/health

# Logs
docker compose -f docker-compose.prod.yml logs -f
```

### Configurar backup automático (cron)

```bash
# Editar crontab
crontab -e

# Agregar esta línea (backup diario a las 2am)
0 2 * * * cd /opt/accesspro && bash scripts/backup.sh >> /var/log/accesspro-backup.log 2>&1
```

### Renovación automática SSL

Let's Encrypt renueva automáticamente. Para verificar:
```bash
docker compose -f docker-compose.prod.yml exec certbot certbot renew --dry-run
```

---

## 📤 Subir a GitHub

### 1. Crear repositorio en GitHub

Ve a [github.com/new](https://github.com/new) y crea un repositorio **privado** llamado `accesspro`.

> 💡 Recomendamos privado para proteger la configuración del proyecto.

### 2. Configurar Git localmente

```bash
cd /ruta/al/proyecto/accesspro

# Inicializar repositorio (si no está inicializado)
git init

# Configurar identidad (solo si es la primera vez)
git config --global user.name "Tu Nombre"
git config --global user.email "tu@email.com"
```

### 3. Primer commit

```bash
# Verificar qué archivos se subirán (NO deben aparecer .env ni .env.prod)
git status

# Agregar todos los archivos
git add .

# Verificar que .env no está incluido
git status | grep .env
# Si aparece, el .gitignore está funcionando mal — NO hagas commit

# Primer commit
git commit -m "feat: AccessPro v2.0 — Sistema de Control de Accesos

- Backend FastAPI + PostgreSQL + Redis dockerizado
- Autenticación JWT con roles (Admin/Supervisor/Operador)
- Dashboard con estadísticas en tiempo real
- Registro de accesos NFC/RFID, biometría, facial
- Gestión de usuarios del sistema con auditoría completa
- CI/CD con GitHub Actions
- Nginx con soporte HTTPS (Let's Encrypt)"
```

### 4. Conectar con GitHub y subir

```bash
# Reemplaza TU_USUARIO con tu usuario de GitHub
git remote add origin https://github.com/TU_USUARIO/accesspro.git
git branch -M main
git push -u origin main
```

### 5. Configurar Secrets en GitHub (para CI/CD)

Ve a tu repositorio → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**:

| Secret | Valor |
|--------|-------|
| `DOCKER_USERNAME` | Tu usuario de Docker Hub |
| `DOCKER_PASSWORD` | Token de acceso Docker Hub |
| `SERVER_HOST` | IP o dominio de tu servidor |
| `SERVER_USER` | Usuario SSH del servidor |
| `SERVER_SSH_KEY` | Clave privada SSH (contenido del archivo `~/.ssh/id_rsa`) |

### 6. Generar clave SSH para el servidor (si no tienes)

```bash
# En tu máquina local
ssh-keygen -t ed25519 -C "github-actions-deploy" -f ~/.ssh/accesspro_deploy

# Copiar clave pública al servidor
ssh-copy-id -i ~/.ssh/accesspro_deploy.pub usuario@IP_SERVIDOR

# El contenido de la clave PRIVADA va en el Secret SERVER_SSH_KEY
cat ~/.ssh/accesspro_deploy
```

### 7. Flujo de trabajo Git recomendado

```
main        ← Producción (se despliega automáticamente)
  │
develop     ← Desarrollo e integración
  │
feature/*   ← Features individuales
fix/*       ← Correcciones de bugs
```

```bash
# Trabajar en una nueva feature
git checkout -b feature/reconocimiento-facial
# ... desarrollar ...
git commit -m "feat: agregar servicio de reconocimiento facial"
git push origin feature/reconocimiento-facial
# Crear Pull Request en GitHub → develop → merge → main → deploy automático
```

---

## 📁 Estructura del Proyecto

```
accesspro/
├── .github/
│   └── workflows/
│       └── ci-cd.yml            # CI/CD GitHub Actions
│
├── backend/
│   ├── Dockerfile               # Multi-stage: development + production
│   ├── entrypoint.sh            # Migraciones + seed + servidor
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       └── 001_initial.py   # Migración inicial
│   └── app/
│       ├── main.py              # FastAPI app + middleware + routers
│       ├── config.py            # Settings con pydantic-settings
│       ├── database.py          # SQLAlchemy engine + session
│       ├── models/              # ORM models (User, AccessLog, Device, etc.)
│       ├── schemas/             # Pydantic schemas (request/response)
│       ├── api/
│       │   ├── auth.py          # Login, me, logout, change-password
│       │   ├── users.py         # CRUD usuarios del sistema
│       │   ├── access_logs.py   # Registro de accesos + stats
│       │   ├── devices.py       # Gestión de dispositivos
│       │   ├── nfc.py           # Endpoint para lectores NFC/RFID
│       │   └── audit.py         # Historial de auditoría
│       └── services/
│           ├── auth.py          # JWT, hashing, guards de rol
│           └── audit.py         # Registro de auditoría
│
├── frontend/
│   └── index.html               # SPA completa (sin dependencias externas)
│
├── nginx/
│   ├── nginx.dev.conf           # Config desarrollo local
│   └── nginx.prod.conf          # Config producción (HTTPS + seguridad)
│
├── scripts/
│   ├── backup.sh                # Backup automático de PostgreSQL
│   └── deploy.sh                # Script de deploy en servidor
│
├── docker-compose.yml           # Desarrollo local
├── docker-compose.prod.yml      # Producción
├── .env.example                 # Plantilla variables desarrollo
├── .env.prod.example            # Plantilla variables producción
├── .gitignore
└── README.md
```

---

## 📡 API Reference

### Autenticación

```http
POST /api/auth/login
Content-Type: application/json

{"email": "admin@accesspro.com", "password": "Admin@2024!"}
```

Todas las demás rutas requieren el header:
```http
Authorization: Bearer <token>
```

### Endpoints principales

| Método | Ruta | Rol mínimo | Descripción |
|--------|------|-----------|-------------|
| `POST` | `/api/auth/login` | Público | Obtener JWT |
| `GET`  | `/api/auth/me` | Operador | Info del usuario actual |
| `GET`  | `/api/users` | Supervisor | Listar usuarios del sistema |
| `POST` | `/api/users` | Admin | Crear usuario |
| `PATCH`| `/api/users/{id}` | Admin | Actualizar usuario |
| `DELETE`| `/api/users/{id}` | Admin | Eliminar usuario |
| `GET`  | `/api/access-logs` | Operador | Listar accesos con filtros |
| `POST` | `/api/access-logs` | Operador | Registrar acceso |
| `GET`  | `/api/access-logs/stats/dashboard` | Operador | Stats del día |
| `GET`  | `/api/devices` | Operador | Listar dispositivos |
| `POST` | `/api/devices` | Supervisor | Agregar dispositivo |
| `POST` | `/api/nfc/read` | Público* | Lectura de tarjeta NFC |
| `GET`  | `/api/nfc/cards` | Operador | Tarjetas autorizadas |
| `POST` | `/api/nfc/cards` | Supervisor | Registrar tarjeta |
| `GET`  | `/api/audit` | Supervisor | Log de auditoría |

> *`/api/nfc/read` se autentica con `X-Device-Key` del dispositivo físico

📖 Documentación completa interactiva: `http://localhost/api/docs`

---

## 💳 Integración de Dispositivos

### Lector NFC/RFID con ESP32

```python
# Firmware MicroPython para ESP32 + RC522
import urequests, json

BACKEND_URL = "http://192.168.1.100/api/nfc/read"
DEVICE_API_KEY = "tu_api_key_del_dispositivo"

def on_card_read(uid):
    try:
        resp = urequests.post(
            BACKEND_URL,
            headers={"X-Device-Key": DEVICE_API_KEY, "Content-Type": "application/json"},
            data=json.dumps({"uid": uid, "device_id": "uuid-del-dispositivo"})
        )
        data = resp.json()
        if data["access"] == "granted":
            relay.on()       # Abre puerta
            buzzer.beep(1)   # Beep OK
        else:
            buzzer.beep(3)   # Beep denegado
    except Exception as e:
        print("Error:", e)
```

### Obtener API key de un dispositivo

1. Ve al panel → **Dispositivos** → Agrega el dispositivo
2. Copia la API key generada automáticamente
3. Configúrala en el firmware de tu dispositivo
4. Úsala en el header `X-Device-Key` o en el body `device_api_key`

---

## 🔧 Comandos Útiles

```bash
# ── Desarrollo ──────────────────────────────────────────
docker compose up -d                    # Levantar en background
docker compose up                       # Levantar con logs
docker compose logs -f backend          # Logs del backend
docker compose logs -f                  # Logs de todos los servicios
docker compose restart backend          # Reiniciar solo el backend
docker compose down                     # Parar (conserva datos)
docker compose down -v                  # Parar y borrar datos

# ── Base de datos ───────────────────────────────────────
docker compose exec backend alembic upgrade head          # Aplicar migraciones
docker compose exec backend alembic revision --autogenerate -m "descripcion"  # Nueva migración
docker compose exec db psql -U accesspro accesspro        # Consola PostgreSQL

# ── Producción ──────────────────────────────────────────
docker compose -f docker-compose.prod.yml up -d           # Levantar en producción
docker compose -f docker-compose.prod.yml logs -f         # Logs producción
bash scripts/backup.sh                                     # Backup manual
bash scripts/deploy.sh                                     # Deploy manual

# ── Útiles ──────────────────────────────────────────────
openssl rand -hex 32                                       # Generar SECRET_KEY
docker system prune -f                                     # Limpiar imágenes sin usar
docker compose exec backend python -c "from app.models import *; print('OK')"  # Test imports
```

---

## 🔒 Checklist de Seguridad para Producción

- [ ] `SECRET_KEY` es único y tiene ≥64 caracteres aleatorios
- [ ] `POSTGRES_PASSWORD` y `REDIS_PASSWORD` son contraseñas fuertes
- [ ] Archivo `.env.prod` **NO** está en el repositorio Git
- [ ] SSL/HTTPS activo con certificado válido
- [ ] Contraseña del admin inicial cambiada en el primer login
- [ ] Puerto 5432 y 6379 **NO** expuestos al exterior en producción
- [ ] Backups automáticos configurados con cron
- [ ] Firewall configurado (solo puertos 80, 443 y 22 abiertos)
- [ ] `ALLOWED_ORIGINS` restringido al dominio propio (no `*`)

---

## 🤝 Contribuir

1. Fork el repositorio
2. Crea tu rama: `git checkout -b feature/mi-feature`
3. Haz commit: `git commit -m 'feat: agregar mi feature'`
4. Push: `git push origin feature/mi-feature`
5. Abre un **Pull Request** hacia `develop`

### Convención de commits

```
feat:     Nueva funcionalidad
fix:      Corrección de bug
docs:     Cambios en documentación
style:    Formato, espacios (sin cambio de lógica)
refactor: Refactorización de código
test:     Agregar o corregir tests
chore:    Mantenimiento (deps, config, etc.)
```

---

## 📄 Licencia

MIT © 2025 AccessPro — Equipo de Seguridad

---

*¿Preguntas o problemas? Abre un [Issue](https://github.com/TU_USUARIO/accesspro/issues) en GitHub.*
