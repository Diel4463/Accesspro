#!/bin/bash
# ─────────────────────────────────────────────────────────
#  AccessPro — Script de Despliegue en Producción
#  Uso en el servidor: bash scripts/deploy.sh
# ─────────────────────────────────────────────────────────
set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🚀 AccessPro — Deploy Producción"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. Pull código más reciente
echo "📥 Actualizando código..."
git pull origin main

# 2. Backup antes de actualizar
echo "📦 Realizando backup de seguridad..."
bash scripts/backup.sh

# 3. Rebuild solo el backend (no toca la BD)
echo "🔨 Reconstruyendo imágenes..."
docker compose -f docker-compose.prod.yml build backend

# 4. Reiniciar con zero-downtime
echo "♻️  Reiniciando servicios..."
docker compose -f docker-compose.prod.yml up -d --no-deps backend nginx

# 5. Verificar salud
echo ""
echo "🏥 Verificando salud de la API..."
sleep 5
STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/api/health)
if [ "$STATUS" == "200" ]; then
    echo "✅ API respondiendo correctamente (HTTP 200)"
else
    echo "⚠️  API no responde correctamente (HTTP $STATUS)"
    echo "   Revisa los logs: docker compose -f docker-compose.prod.yml logs backend"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✅ Deploy completado"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
