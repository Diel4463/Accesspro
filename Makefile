# ─────────────────────────────────────────────────────────
#  AccessPro — Makefile
#  Uso: make <comando>
# ─────────────────────────────────────────────────────────

.PHONY: up down logs restart build shell db-shell migrate backup help

# ── Desarrollo ─────────────────────────────────────────
up:          ## Levantar todos los servicios
	docker compose up -d

up-logs:     ## Levantar y mostrar logs en tiempo real
	docker compose up

down:        ## Parar servicios (conserva datos)
	docker compose down

down-clean:  ## Parar y BORRAR todos los datos
	docker compose down -v

restart:     ## Reiniciar solo el backend
	docker compose restart backend

build:       ## Reconstruir imágenes (tras cambios en requirements.txt)
	docker compose build --no-cache backend

logs:        ## Ver logs en tiempo real
	docker compose logs -f

logs-backend: ## Ver solo logs del backend
	docker compose logs -f backend

status:      ## Ver estado de los contenedores
	docker compose ps

# ── Base de Datos ───────────────────────────────────────
migrate:     ## Aplicar migraciones pendientes
	docker compose exec backend alembic upgrade head

migration:   ## Crear nueva migración (uso: make migration MSG="descripcion")
	docker compose exec backend alembic revision --autogenerate -m "$(MSG)"

db-shell:    ## Abrir consola PostgreSQL
	docker compose exec db psql -U accesspro accesspro

# ── Utilidades ──────────────────────────────────────────
shell:       ## Abrir shell en el contenedor backend
	docker compose exec backend bash

backup:      ## Realizar backup de la base de datos
	bash scripts/backup.sh

health:      ## Verificar salud de la API
	curl -s http://localhost/api/health | python3 -m json.tool

# ── Producción ──────────────────────────────────────────
prod-up:     ## Levantar en producción
	docker compose -f docker-compose.prod.yml up -d

prod-down:   ## Bajar producción
	docker compose -f docker-compose.prod.yml down

prod-logs:   ## Logs de producción
	docker compose -f docker-compose.prod.yml logs -f

prod-deploy: ## Deploy en producción
	bash scripts/deploy.sh

help:        ## Mostrar esta ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'
