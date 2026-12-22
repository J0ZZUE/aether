# Changelog

Todos los cambios notables de **Aether** se documentarán en este archivo.
El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

## [0.2.0] — 2026-12-22

### Added
- **Orquestador real (`orchestrator.py`):** conexión a adaptadores con `CircuitBreaker`, *fallback* automático a Ollama y degradación controlada en Markdown con citas inline `[1]`.
- **Observabilidad:** endpoint real `GET /metrics` (Prometheus) y `GET /conversations/{id}/runs` (**Run Trace Inspector**).
- **UX Pro en Chat:** renderizado Markdown seguro + bloques de código con botón **Copiar**, citas inline clicables, selector de Proveedor/Agente, exportación `.md`, pestañas `Citas | Trazas` y eliminación de conversaciones.
- **Comunidad Open Source:** `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, plantillas de Issue/PR, badge real de CI y Roadmap público en ambos READMEs.

## [0.1.0] — 2026-12-22

### Added
- **Compuertas aprobadas:** `docs/es/compuerta-1..3` (`v1.1`) y evidencia real de piloto `docs/validation/compuerta-3.5-piloto-tecnico.md` (`PASÓ`).
- **ADRs:** `ADR-001` a `ADR-006` en `docs/adr/`.
- **Backend modular (9 módulos):** Identidad (`HttpOnly` + CSRF), Espacios/Carpetas/Colecciones (RBAC), Proveedores/Modelos (Ollama, OpenAI-compatible, Anthropic, Gemini + AES-256-GCM + SSRF), Documentos seguros (PDF/MD/TXT/DOCX + anti-*zip-bomb*), RAG híbrido (RRF), Agentes (*default-deny* + `prompt_version`), Memoria configurable, Conversaciones (SSE + cancelación) y Administración (cuotas FinOps y auditoría).
- **Migraciones Alembic:** `0001`, `0002` y `0003` reversibles.
- **Frontend completo:** React 19 + TypeScript `strict` + Tailwind v4, tokens claro/oscuro, `StatusState` (8 estados operativos) y 7 pantallas funcionales.
- **CI/CD, seguridad y entrega:** `.github/workflows/ci.yml` (ruff, mypy, pytest, tsc, vitest, build, Trivy, SBOM CycloneDX), Dependabot, `SECURITY.md`, Runbook operativo, banners SVG adaptativos, **8 capturas reales Retina 2× (`2880×1800`)**, verificación E2E en Docker Compose + PostgreSQL 16 (p95 `5.6 ms`, persistencia tras reinicio) y `README.md`/`README.en.md` sincronizados.
