<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/aether-banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./docs/aether-banner-light.svg">
  <img alt="Aether — Ecosistema modular de inteligencia artificial" src="./docs/aether-banner-light.svg" width="100%">
</picture>

> Español (canónico) | [English](./README.en.md)

Plataforma modular de IA orientada a **uso real**: modelos locales (**Ollama**) y proveedores externos (**OpenAI-compatible**, **Anthropic** y **Google Gemini**), agentes con permisos granulares, ingestión segura de documentos (**PDF, MD, TXT y DOCX**), **RAG híbrido con citas verificables**, memoria configurable y espacios de trabajo aislados.

## Los 9 módulos implementados (`v0.1.0`)

| Módulo | Responsabilidades clave |
| :--- | :--- |
| **1. Identidad** | Argon2id, JWT corto (`15 min`), Refresh rotatorio en cookie `HttpOnly`, **CSRF *double-submit*** y auditoría. |
| **2. Conversaciones** | Chats persistentes, streaming **SSE** (`token`, `citation`, `usage`, `done`, `cancelled`) y cancelación cooperativa. |
| **3. Modelos y Proveedores** | Adaptadores para **Ollama**, **OpenAI-compatible**, **Anthropic** y **Google Gemini**; **AES-256-GCM** y bloqueo **SSRF**. |
| **4. Agentes** | Prompts versionados (`prompt_version`) y 6 herramientas seguras (`calculator` AST) bajo política ***default-deny***. |
| **5. Documentos** | Validación MIME/*magic bytes*, límite `25 MB`, anti-*zip-bomb* (`500` entradas / `50 MB`) para PDF, MD, TXT y DOCX. |
| **6. RAG Híbrido** | Búsqueda vectorial + léxica con **RRF (`k=60`)**, aislamiento por `workspace_id` y citas verificables. |
| **7. Memoria** | Memoria persistente configurable por usuario/espacio con inspección y borrado definitivo. |
| **8. Espacios** | Proyectos, carpetas, colecciones y matriz RBAC (`workspace_admin`, `member`, `viewer`). |
| **9. Administración** | Cuotas FinOps (`429` RFC 9457), resumen de consumo y `audit_logs` en UTC. |

## Evidencia de verificación (`v0.1.0`)

| Suite / Control | Estado | Resultado |
| :--- | :---: | :--- |
| Piloto Técnico **Compuerta 3.5** (`P1` Ollama + `P2` Docs/`pgvector`) | **`PASÓ`** | `cancel_latency = 15.4 ms`, `zip-bomb` bloqueado, `HNSW + RRF` aislado |
| Backend `pytest` | **`PASÓ`** | `21 passed` (auth, CSRF, aislamiento, SSRF, `zip-bomb`, agentes, SSE, cuotas) |
| Backend `ruff` & `mypy --strict` | **`PASÓ`** | `All checks passed!`, `no issues found in 63 source files` |
| Frontend `tsc --noEmit` & `vite build` | **`PASÓ`** | Sin errores de tipo; bundle compilado |
| Frontend `vitest run` | **`PASÓ`** | `2 passed` (Login/Registro, modo oscuro y 8 estados operativos) |
| `docker compose config` | **`PASÓ`** | Topología validada con redes aisladas |

## Arranque rápido (local)

```bash
cp .env.example .env
docker compose up -d postgres valkey minio api worker web
```

Para habilitar **Ollama** local (perfil opcional):

```bash
docker compose --profile local-ai up -d ollama
```

## Documentación y gobernanza

- **Compuertas:** [Compuerta 1](./docs/es/compuerta-1-expediente-tecnico.md) · [Compuerta 2](./docs/es/compuerta-2-diseno-tecnico.md) · [Compuerta 3](./docs/es/compuerta-3-validacion-tecnica.md) · [Piloto 3.5](./docs/validation/compuerta-3.5-piloto-tecnico.md)
- **ADRs:** `docs/adr/ADR-001` a `ADR-006`
- **Operación y seguridad:** [Runbook](./docs/es/operacion-runbook.md) · [SECURITY.md](./SECURITY.md) · [NOTICE](./NOTICE) · [LICENSE](./LICENSE) · [CHANGELOG.md](./CHANGELOG.md)
