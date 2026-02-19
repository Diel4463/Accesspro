#!/bin/bash
set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  AccessPro Backend — Iniciando..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo "⏳ Esperando a PostgreSQL..."
until python -c "
import psycopg2, os, sys
try:
    psycopg2.connect(os.environ['DATABASE_URL'])
    print('✅ PostgreSQL listo')
except Exception as e:
    print(f'   Esperando... ({e})')
    sys.exit(1)
" 2>/dev/null; do sleep 2; done

echo ""
echo "🗄️  Ejecutando migraciones Alembic..."
alembic upgrade head

echo ""
echo "👤 Verificando usuario administrador inicial..."
python -c "
import os, sys
sys.path.insert(0, '/app')

from passlib.context import CryptContext
import psycopg2

db_url = os.environ['DATABASE_URL']
email    = os.getenv('FIRST_ADMIN_EMAIL', 'admin@accesspro.com')
password = os.getenv('FIRST_ADMIN_PASSWORD', 'Admin@2024!')

pwd_ctx = CryptContext(schemes=['bcrypt'], deprecated='auto')
hashed  = pwd_ctx.hash(password)

conn = psycopg2.connect(db_url)
conn.autocommit = True
cur = conn.cursor()

cur.execute('SELECT id FROM users WHERE email = %s', (email,))
if cur.fetchone():
    print(f'ℹ️  Admin ya existe: {email}')
else:
    import uuid
    from datetime import datetime
    cur.execute(
        '''INSERT INTO users (id, email, full_name, hashed_password, role, is_active, created_at, updated_at)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''',
        (str(uuid.uuid4()), email, 'Administrador Sistema', hashed, 'admin', True, datetime.utcnow(), datetime.utcnow())
    )
    print(f'✅ Admin creado: {email}')

cur.close()
conn.close()
"

echo ""
echo "🚀 Iniciando servidor FastAPI..."
exec "$@"
