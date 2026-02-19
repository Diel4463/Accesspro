from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from app.database import Base, engine
from app.config import settings
from app.api import auth, users, access_logs, devices, nfc, audit
import app.models  # registrar todos los modelos

# Crear tablas (respaldado por Alembic en producción)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AccessPro API",
    description="""
## 🔐 AccessPro — Sistema de Control de Accesos

API REST completa para gestión de accesos físicos con soporte para:
- 💳 Lectores NFC/RFID
- 🖐 Biometría
- 👤 Reconocimiento Facial
- 🔵 Bluetooth BLE

### Autenticación
Usa `POST /api/auth/login` para obtener un JWT Bearer token.
""",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# ── Middleware ─────────────────────────────────────────────────────────
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────
prefix = "/api"
app.include_router(auth.router,        prefix=prefix)
app.include_router(users.router,       prefix=prefix)
app.include_router(access_logs.router, prefix=prefix)
app.include_router(devices.router,     prefix=prefix)
app.include_router(nfc.router,         prefix=prefix)
app.include_router(audit.router,       prefix=prefix)


@app.get("/api/health", tags=["Sistema"])
def health():
    return {"status": "ok", "version": "2.0.0", "env": settings.ENVIRONMENT}
