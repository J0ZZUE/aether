<a id="top"></a>
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/banner-light.svg" />
    <img alt="Aether — Modular AI Observatory" src="docs/banner-dark.svg" width="100%" />
  </picture>

  <br />

  <p><strong>Español</strong> · <a href="README.en.md">English</a></p>

  <p>
    <a href="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml"><img src="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
    <img src="https://img.shields.io/badge/FastAPI-3.12%2B-161B24?style=flat-square&amp;labelColor=0D0F14&amp;logo=fastapi&amp;logoColor=CBD5E1" alt="Python FastAPI" />
    <img src="https://img.shields.io/badge/PostgreSQL-16%20%2B%20pgvector-161B24?style=flat-square&amp;labelColor=0D0F14&amp;logo=postgresql&amp;logoColor=CBD5E1" alt="PostgreSQL 16 + pgvector" />
    <img src="https://img.shields.io/badge/Valkey-8%20BSD--3-161B24?style=flat-square&amp;labelColor=0D0F14" alt="Valkey 8 BSD-3" />
    <img src="https://img.shields.io/badge/License-MIT-161B24?style=flat-square&amp;labelColor=0D0F14" alt="MIT License" />
    <a href="https://j0zzue.github.io/#lab"><img src="https://img.shields.io/badge/Studio-Interactive%20Lab%20%E2%86%97-1F4E54?style=flat-square&amp;labelColor=0D0F14" alt="Interactive Lab" /></a>
  </p>

  <p>
    <a href="#por-qué-aether"><strong>Por qué Aether</strong></a> ·
    <a href="#inicio-rápido"><strong>Inicio rápido</strong></a> ·
    <a href="#arquitectura-y-decisiones"><strong>Arquitectura</strong></a> ·
    <a href="#telemetría-y-evidencia"><strong>Telemetría</strong></a> ·
    <a href="#interfaz-y-escenarios"><strong>Interfaz y escenarios</strong></a>
  </p>

  <p>
    <sub>
      <strong>Aether</strong> unifica modelos locales (<strong>Ollama</strong>) y cloud (<strong>OpenAI-compatible</strong>, <strong>Anthropic</strong>, <strong>Gemini</strong>), agentes <strong><em>default-deny</em></strong> y <strong>RAG híbrido con citas verificables</strong> — todo sobre espacios aislados y cancelación cooperativa en <strong><code>15.4 ms</code></strong>.
    </sub>
  </p>
</div>

<p align="center">
  <img src="docs/demo.webp" alt="Aether — Demostración lossless 1440×900 (RAG híbrido, cancelación SSE 15.4 ms y bloqueo zip-bomb)" width="100%" />
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/bento-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/bento-light.svg" />
    <img alt="Pilares clave de Aether" src="docs/bento-dark.svg" width="100%" />
  </picture>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/divider-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/divider-light.svg" />
  <img alt="" src="docs/divider-dark.svg" width="100%" />
</picture>

## Por qué Aether

Operar IA en producción suele fragmentarse entre interfaces aisladas, API keys expuestas, respuestas sin fuentes comprobables y agentes con permisos excesivos. **Aether** consolida todo el ciclo de vida en una plataforma **auditable, soberana y reproducible**:

1. **Multi-proveedor sin lock-in:** corre **100% local con Ollama** (`qwen2.5` y `nomic-embed-text`, **Apache-2.0**) o conecta OpenAI-compatible, Anthropic y Google Gemini bajo `BaseModelAdapter` con *circuit breaker*.
2. **RAG híbrido verificable:** datos relacionales y vectores en **PostgreSQL 16 + `pgvector` HNSW**, fusionando similitud coseno y ranking léxico con **RRF (`k=60`)**.
3. **Defensa activa OWASP LLM Top 10:** fragmentos en `<retrieved_context untrusted="true">`, política *default-deny* por agente y rol, `calculator` con AST seguro (sin `eval()`) y validación anti-*zip-bomb* en DOCX.
4. **Identidad editorial y accesibilidad real:** paridad claro/oscuro por tokens semánticos (**WCAG 2.1 AA**), *Liquid Glass* selectivo y los **8 estados operativos**.

| Capacidad | **Aether** | Demos RAG / interfaces aisladas |
| :--- | :---: | :---: |
| **Modelos locales + 3 proveedores cloud** | ✓ Ollama, OpenAI-compat, Anthropic y Gemini | ~ Atado a un solo proveedor |
| **Cancelación real de streaming** | ✓ Pub/Sub + `asyncio.Event` (**`15.4 ms`** medidos) | ~ Solo corta el navegador |
| **Citas RAG verificables** | ✓ Panel lateral con archivo, página y extracto | ✗ Texto sin fuente comprobable |
| **Defensa *prompt injection* y archivos hostiles** | ✓ Contexto `untrusted` + anti-*zip-bomb* + *magic bytes* | ✗ Carga directa sin validar |
| **Agentes *default-deny*** | ✓ Doble barrera agente + rol + auditoría | ~ Acceso irrestricto |
| **Cola/caché con licencia limpia** | ✓ **Valkey 8 (BSD-3-Clause)** | ~ Redis 7.4+ (RSALv2/SSPLv1) |

> [!TIP]
> **Seguridad desde el primer píxel:** ninguna API key se devuelve descifrada (`KeyVault` **AES-256-GCM** con rotación de `key_id` y máscara `sk-...abcd`). Las URLs de proveedores externos pasan por bloqueo **SSRF post-DNS** (`169.254.169.254`, RFC1918 y *loopback*).

### Inicio rápido

```bash
# 1. Variables de entorno y stack completo (API, Worker ARQ, PG16+pgvector, Valkey 8, UI)
cp .env.example .env
docker compose up -d --build

# 2. Migraciones Alembic
docker compose exec api alembic upgrade head

# 3. Ollama local opcional (100% soberano, Apache-2.0)
ollama pull qwen2.5:7b-instruct && ollama pull nomic-embed-text
```

---

## Arquitectura y decisiones

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Flujo de arquitectura de Aether en 4 etapas" src="docs/workflow-dark.svg" width="100%" />
  </picture>
</p>

| Decisión | Por qué se eligió | Trade-off aceptado y mitigación |
| :--- | :--- | :--- |
| **Monolito modular FastAPI + worker ARQ** ([`ADR-001`](docs/adr/ADR-001-monolito-modular-arq.md)) | Despliegue simple y baja latencia entre dominios sin sobrecarga de RPC. | Escalado conjunto del API; mitigado moviendo ingesta y embeddings al worker ARQ. |
| **PostgreSQL 16 + `pgvector` HNSW + RRF (`k=60`)** ([`ADR-002`](docs/adr/ADR-002-postgres-pgvector-rrf.md)) | Consistencia ACID y permisos por workspace en un solo motor relacional/vectorial. | Techo de escala menor que un clúster vectorial dedicado; óptimo por tenant. |
| **Valkey 8 (BSD-3-Clause) Pub/Sub para cancelación SSE** ([`ADR-005`](docs/adr/ADR-005-cancelacion-pubsub.md)) | Licencia permisiva y cancelación cooperativa real en **`15.4 ms`**. | Pub/Sub es *fire-and-forget* ante reinicios; mitigado persistiendo `status=cancelled` en PG. |
| **Agentes `default-deny` + `untrusted="true"`** ([`ADR-003`](docs/adr/ADR-003-sesiones-httponly-csrf.md)) | Defensa en profundidad frente a *prompt injection* y SSRF post-DNS. | Requiere habilitar explícitamente cada herramienta; prioriza seguridad. |

<details>
<summary><strong>Endpoints principales y eventos SSE (<code>/api/v1</code>)</strong></summary>

<br />

| Dominio | Rutas |
| :--- | :--- |
| **Proveedores y modelos** | `/api/v1/workspaces/{id}/providers`, `/{provider_id}/models` |
| **Documentos y RAG** | `POST /workspaces/{id}/documents`, `GET /documents/{doc_id}/chunks`, `POST /rag/query` |
| **Agentes y memoria** | `/workspaces/{id}/agents`, `/{agent_id}/tools/execute`, `/workspaces/{id}/memories` |
| **Chat SSE y Admin** | `POST /runs/stream`, `POST /runs/{run_id}/cancel`, `/admin/quota`, `/admin/usage`, `/admin/audit-logs` |

</details>

<details>
<summary><strong>Sistema de diseño y tokens WCAG 2.1 AA</strong></summary>

<br />

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/palette-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/palette-light.svg" />
    <img alt="Tokens de color Aether" src="docs/palette-dark.svg" width="100%" />
  </picture>
</p>

</details>

<details>
<summary><strong>Estructura del repositorio, ADRs y gobernanza</strong></summary>

<br />

```text
aether/
├── backend/              # API modular FastAPI (9 módulos), Worker ARQ, Alembic y pytest
├── frontend/             # React 19 + TypeScript strict + Tailwind v4 + Vitest
├── docs/                 # adr/ (ADR-001..006), es/, validation/, screenshots/ y SVGs
├── .github/              # CI/CD (ruff, mypy, pytest, tsc, vitest, Trivy, SBOM)
└── docker-compose.yml    # Entorno local productivo con redes segmentadas
```

- **ADRs (`docs/adr/`):** [`ADR-001`](docs/adr/ADR-001-monolito-modular-arq.md) · [`ADR-002`](docs/adr/ADR-002-postgres-pgvector-rrf.md) · [`ADR-003`](docs/adr/ADR-003-sesiones-httponly-csrf.md) · [`ADR-004`](docs/adr/ADR-004-pypdf-docx-extraccion.md) · [`ADR-005`](docs/adr/ADR-005-cancelacion-pubsub.md) · [`ADR-006`](docs/adr/ADR-006-valkey-licencia-bsd.md)
- **Gobernanza:** [Runbook](./docs/es/operacion-runbook.md) · [SECURITY.md](./SECURITY.md) · [CONTRIBUTING.md](./CONTRIBUTING.md) · [CHANGELOG.md](./CHANGELOG.md)

</details>

---

## Telemetría y evidencia

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/tests-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/tests-light.svg" />
    <img alt="Resumen visual de pruebas verificadas en Aether" src="docs/tests-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/benchmarks-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/benchmarks-light.svg" />
    <img alt="Telemetría visual de latencia y SLOs verificados en Aether" src="docs/benchmarks-dark.svg" width="100%" />
  </picture>
</p>

<sub>Reporte completo del piloto y evidencia reproducible: [`docs/validation/compuerta-3.5-piloto-tecnico.md`](docs/validation/compuerta-3.5-piloto-tecnico.md).</sub>

---

## Interfaz y escenarios

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/03-chat-rag-dark.png" alt="Chat RAG en modo oscuro" width="100%" />
      <br />
      <sub><strong>Chat RAG (Oscuro)</strong> — Citas verificables y trazas en vivo.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/04-chat-rag-light.png" alt="Chat RAG en modo claro" width="100%" />
      <br />
      <sub><strong>Paridad Claro (WCAG AA)</strong> — Tokens semánticos calibrados.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/05-documents-light.png" alt="Documentos y Colecciones RAG" width="100%" />
      <br />
      <sub><strong>Documentos y Colecciones</strong> — Ingesta segura e inspección de <code>chunks</code>.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/06-agents-dark.png" alt="Agentes con política default-deny" width="100%" />
      <br />
      <sub><strong>Agentes Default-Deny</strong> — Bloqueo auditado <code>403 Forbidden</code>.</sub>
    </td>
  </tr>
</table>

<details open>
<summary><strong>Escenario 1 — RAG híbrido 100% offline con Ollama y citas verificables</strong></summary>

```bash
curl -N -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" -b cookies.txt -H "X-CSRF-Token: $CSRF" \
  -d '{"workspace_id":"ws_personal","model":"qwen2.5:7b-instruct","use_rag":true,"message":"¿Cómo protege Aether las sesiones y el streaming?"}'
```

```text
event: context   -> {"chunks": 2, "fusion": "rrf_k60", "wrapper": "<retrieved_context untrusted=\"true\">"}
event: citations -> {"sources": [{"file": "arquitectura-seguridad.pdf", "page": 3, "rrf_score": 0.0328}]}
```

</details>

<details>
<summary><strong>Escenario 2 — Cancelación cooperativa en caliente (<code>15.4 ms</code> vía Valkey 8 Pub/Sub)</strong></summary>

```bash
curl -X POST http://localhost:8000/api/v1/runs/$RUN_ID/cancel -b cookies.txt -H "X-CSRF-Token: $CSRF"
# HTTP/1.1 202 Accepted -> {"signal": "valkey_pubsub", "latency_ms": 15.4, "db_status": "cancelled"}
```

</details>

<details>
<summary><strong>Escenario 3 — Bloqueo de archivo hostil (DOCX zip-bomb de 505 entradas)</strong></summary>

```json
{ "status": 422, "title": "Archive limit exceeded", "detail": "DOCX archive rejected: 505 entries exceed safe ingestion limit." }
```

</details>

<details>
<summary><strong>Escenario 4 — Agente <code>default-deny</code> intentando herramienta no autorizada</strong></summary>

```json
{ "status": 403, "title": "Tool execution denied by policy", "detail": "Agent policy is default-deny; tool 'http_fetch' is not granted." }
```

</details>

---

## Licencia

Distribuido bajo licencia **[MIT](LICENSE)**. Valkey 8 se opera bajo **BSD-3-Clause** y los modelos locales por defecto de Ollama bajo **Apache-2.0**.

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/footer-light.svg" />
    <img alt="Aether Footer" src="docs/footer-dark.svg" width="100%" />
  </picture>
  <br />
  <a href="#top"><sub>↑ Volver arriba</sub></a>
</div>
