#!/bin/bash
# ─────────────────────────────────────────────────────────
#  AccessPro — Script de Backup de Base de Datos
#  Uso: bash scripts/backup.sh
#  Cron: 0 2 * * * /path/to/accesspro/scripts/backup.sh
# ─────────────────────────────────────────────────────────
set -e

BACKUP_DIR="./backups"
DATE=$(date +%Y%m%d_%H%M%S)
FILENAME="${BACKUP_DIR}/accesspro_${DATE}.sql.gz"

mkdir -p "$BACKUP_DIR"

echo "📦 Iniciando backup: $FILENAME"

# Cargar variables de entorno
if [ -f .env.prod ]; then
    source .env.prod
elif [ -f .env ]; then
    source .env
fi

# Ejecutar pg_dump dentro del contenedor
docker compose exec -T db pg_dump \
    -U "${POSTGRES_USER:-accesspro}" \
    "${POSTGRES_DB:-accesspro}" \
    | gzip > "$FILENAME"

echo "✅ Backup completado: $FILENAME ($(du -sh $FILENAME | cut -f1))"

# Eliminar backups de más de 30 días
find "$BACKUP_DIR" -name "*.sql.gz" -mtime +30 -delete
echo "🧹 Backups antiguos limpiados"
