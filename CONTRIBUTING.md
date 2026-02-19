# 🤝 Guía de Contribución — AccessPro

## Flujo de trabajo

```
main        ← Producción (protegida, solo merge via PR)
develop     ← Integración (rama principal de trabajo)
feature/*   ← Nuevas funcionalidades
fix/*       ← Correcciones de bugs
hotfix/*    ← Correcciones urgentes a producción
```

## Cómo contribuir

1. **Fork** o clona el repositorio
2. Crea tu rama desde `develop`:
   ```bash
   git checkout develop
   git checkout -b feature/nombre-de-la-feature
   ```
3. Desarrolla y haz commits con la convención:
   - `feat:` Nueva funcionalidad
   - `fix:` Corrección de bug
   - `docs:` Documentación
   - `refactor:` Refactorización
4. Push y abre un Pull Request hacia `develop`

## Configurar entorno de desarrollo

```bash
# 1. Clonar
git clone https://github.com/TU_USUARIO/accesspro.git
cd accesspro

# 2. Configurar entorno
cp .env.example .env

# 3. Levantar
docker compose up -d

# 4. Verificar
curl http://localhost/api/health
```

## Estándares de código

- **Python**: Formatear con `ruff format` y verificar con `ruff check`
- **Commits**: Seguir convención Conventional Commits
- **APIs**: Documentar con docstrings en los endpoints
- **Tests**: Agregar tests en `backend/tests/` para nuevas funcionalidades
