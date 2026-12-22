# Contribuir a Aether

¡Gracias por tu interés en contribuir a **Aether**! Este proyecto sigue un flujo disciplinado de ingeniería con tipado estricto, pruebas automatizadas y seguridad desde el diseño.

## 1. Entorno local

```bash
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
pytest -q && ruff check app tests && mypy app

# Frontend
cd ../frontend
npm install
npm run typecheck && npm run test && npm run build
```

## 2. Reglas para Pull Requests
- Todo cambio arquitectónico significativo requiere registrar o actualizar un **ADR** en `docs/adr/`.
- No incluir secretos, `.env` ni claves reales en commits o pruebas.
- Los cambios en Backend deben pasar `pytest`, `ruff` y `mypy --strict`.
- Los cambios en Frontend deben pasar `tsc --noEmit`, `vitest run` y `vite build`.
- Respetar licencias permisivas (MIT / BSD / Apache-2.0); evitar incorporar dependencias AGPL en el núcleo de producto.
