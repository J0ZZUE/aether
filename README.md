<a id="top"></a>
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/banner-light.svg" />
    <img alt="Aether — Modular AI Observatory" src="docs/banner-dark.svg" width="100%" />
  </picture>

  <br />

  <p>
    <strong>Español</strong> · <a href="README.en.md">English</a>
  </p>

  <p>
    <a href="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml"><img src="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
    <img src="https://img.shields.io/badge/Python%20%2F%20FastAPI-3.12%2B-009688?style=flat-square&logo=fastapi&logoColor=white" alt="Python FastAPI" />
    <img src="https://img.shields.io/badge/PostgreSQL-16%20%2B%20pgvector-336791?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL 16 + pgvector" />
    <img src="https://img.shields.io/badge/Valkey-8%20(BSD--3)-38BDF8?style=flat-square" alt="Valkey 8 BSD-3" />
    <img src="https://img.shields.io/badge/React-19-2563EB?style=flat-square&logo=react&logoColor=white" alt="React 19" />
    <img src="https://img.shields.io/badge/License-MIT-3B82F6?style=flat-square" alt="MIT License" />
  </p>

  <p>
    <a href="#por-qué-aether"><strong>Por qué Aether</strong></a> ·
    <a href="#recorrido-visual"><strong>Recorrido visual</strong></a> ·
    <a href="#arquitectura-y-módulos"><strong>Arquitectura</strong></a> ·
    <a href="#evidencia-y-benchmarks"><strong>Evidencia</strong></a> ·
    <a href="#inicio-rápido"><strong>Inicio rápido</strong></a> ·
    <a href="#roadmap"><strong>Roadmap</strong></a>
  </p>

  <p align="center">
    <sub>
      <strong>Aether</strong> unifica modelos locales (<strong>Ollama</strong>) y proveedores cloud (<strong>OpenAI-compatible</strong>, <strong>Anthropic</strong>, <strong>Google Gemini</strong>), agentes con permisos <strong><em>default-deny</em></strong>, ingestión documental segura y <strong>RAG híbrido con citas verificables</strong> — todo sobre espacios aislados y operación reproducible.
    </sub>
  </p>
</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/03-chat-rag-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/04-chat-rag-light.png" />
    <img alt="Panel principal de Chat RAG de Aether con citas verificables en vivo" src="docs/screenshots/03-chat-rag-dark.png" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/bento-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/bento-light.svg" />
    <img alt="Pilares clave de Aether" src="docs/bento-dark.svg" width="100%" />
  </picture>
</p>

<br />
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/divider-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/divider-light.svg" />
  <img alt="" src="docs/divider-dark.svg" width="100%" />
</picture>

## Por qué Aether

Operar IA en producción suele fragmentarse entre interfaces aisladas, API keys expuestas, respuestas sin fuentes comprobables y agentes con permisos excesivos. **Aether** consolida todo el ciclo de vida en una plataforma **auditable, soberana y lista para operación real**:

1. **Multi-proveedor sin lock-in:** corre **100% local con Ollama** (`qwen2.5` y `nomic-embed-text`, **Apache-2.0**) o conecta OpenAI-compatible, Anthropic y Google Gemini bajo un contrato unificado `BaseModelAdapter` con *circuit breaker*.
2. **RAG híbrido verificable:** datos relacionales y vectores en **PostgreSQL 16 + `pgvector` HNSW**, fusionando similitud coseno y ranking léxico con **Reciprocal Rank Fusion (RRF, `k=60`)**.
3. **Defensa activa OWASP LLM Top 10:** fragmentos encapsulados en `<retrieved_context untrusted="true">`, política *default-deny* por agente y por rol, `calculator` con AST seguro (sin `eval()`) y validación anti-*zip-bomb* en DOCX.
4. **Identidad editorial y accesibilidad real:** paridad claro/oscuro por tokens semánticos (**WCAG 2.1 AA**), *Liquid Glass* selectivo y los **8 estados operativos** obligatorios.

| Capacidad | **Aether** | Demos RAG / interfaces aisladas |
| :--- | :---: | :---: |
| **Modelos locales + 3 proveedores cloud** | ✓ Ollama, OpenAI-compat, Anthropic y Gemini | ~ Atado a un solo proveedor |
| **Cancelación real de streaming** | ✓ Pub/Sub + `asyncio.Event` (**`15.4 ms`** medidos) | ~ Solo corta el navegador |
| **Citas RAG verificables** | ✓ Panel lateral con archivo, página y extracto | ✗ Texto sin fuente comprobable |
| **Defensa *prompt injection* y archivos hostiles** | ✓ Contexto `untrusted` + anti-*zip-bomb* + *magic bytes* | ✗ Carga directa sin validar |
| **Agentes con permisos *default-deny*** | ✓ Doble barrera agente + rol + auditoría | ~ Acceso irrestricto a herramientas |
| **Licencia limpia en cola/caché** | ✓ **Valkey 8 (BSD-3-Clause)** | ~ Redis 7.4+ (RSALv2/SSPLv1) |
| **Errores estandarizados** | ✓ **RFC 9457** (`application/problem+json`) | ~ Mensajes heterogéneos |

> [!TIP]
> **Seguridad desde el primer píxel:** ninguna API key se devuelve descifrada (`KeyVault` **AES-256-GCM** con rotación de `key_id` y máscara `sk-...abcd`). Las URLs de proveedores externos pasan por bloqueo **SSRF post-DNS** rechazando rangos privados, *loopback* y metadata cloud (`169.254.169.254`).

---

## Recorrido visual

<p align="center">
  <img src="docs/demo.webp" alt="Demostración en vivo 24-bit de Aether ejecutando pruebas reales (RAG, cancelación SSE 15.4 ms, anti-zip-bomb)" width="100%" />
</p>

### Acceso Zero-Trust con paridad Claro / Oscuro

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/02-auth-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/01-auth-light.png" />
    <img alt="Pantalla de acceso de Aether con sesiones HttpOnly y CSRF" src="docs/screenshots/02-auth-dark.png" width="100%" />
  </picture>
</p>

### Paleta de comandos `⌘K` (Liquid Glass)

<p align="center">
  <img src="docs/screenshots/10-command-palette-dark.png" alt="Paleta de comandos ⌘K de Aether en Liquid Glass" width="100%" />
</p>

Capturas **Retina `2×` (`2880×1800`)** de la interfaz real `v0.2.0` con **paridad Claro / Oscuro**:

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/05-documents-light.png" alt="Módulo de Documentos y Colecciones RAG" width="100%" />
      <br />
      <sub><strong>Documentos y Colecciones</strong> — Zona <em>drag-and-drop</em>, badges por formato e inspección de <code>chunks</code> indexados.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/06-agents-dark.png" alt="Módulo de Agentes con política default-deny" width="100%" />
      <br />
      <sub><strong>Agentes y permisos</strong> — Tool runner en vivo demostrando bloqueo real <code>403 Default-Deny</code>.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/07-providers-light.png" alt="Configuración multi-proveedor en Aether" width="100%" />
      <br />
      <sub><strong>Modelos y Proveedores</strong> — Ollama local, OpenAI-compatible, Anthropic y Gemini; claves enmascaradas (<code>sk-...abcd</code>).</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/08-memory-dark.png" alt="Módulo de Memoria persistente" width="100%" />
      <br />
      <sub><strong>Memoria persistente</strong> — Fichas con filtro en vivo, <code>scope</code>, fecha localizada y borrado definitivo.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/09-admin-dark.png" alt="Panel de Administración, cuota FinOps y auditoría" width="100%" />
      <br />
      <sub><strong>Administración y Auditoría</strong> — Barra FinOps, KPIs <code>tabular-nums</code> y filtros por tipo de evento.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/04-chat-rag-light.png" alt="Chat RAG de Aether en modo claro con citas verificables" width="100%" />
      <br />
      <sub><strong>Chat RAG (Modo Claro)</strong> — Tema calibrado WCAG 2.1 AA con citas verificables y bloques Markdown.</sub>
    </td>
  </tr>
</table>

---

## Arquitectura y módulos

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Flujo de arquitectura de Aether en 4 etapas" src="docs/workflow-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Flujo de ejecución de Aether en 4 etapas" src="docs/workflow-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/modules-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/modules-light.svg" />
    <img alt="Mapa de los 9 módulos funcionales de Aether" src="docs/modules-dark.svg" width="100%" />
  </picture>
</p>

<details>
<summary><strong>Endpoints principales y eventos SSE (<code>/api/v1</code>)</strong></summary>

<br />

| Área | Rutas |
| :--- | :--- |
| **Salud y métricas** | `GET /api/v1/health`, `GET /api/v1/health/ready`, `GET /metrics` (Prometheus), `GET /api/v1/openapi.json` |
| **Auth y sesiones** | `POST /api/v1/auth/register`, `POST /login`, `POST /refresh`, `POST /logout`, `GET /me` |
| **Espacios y RBAC** | `/api/v1/workspaces`, `/{id}/members`, `/{id}/folders`, `/{id}/collections` |
| **Proveedores y modelos** | `/api/v1/workspaces/{id}/providers`, `/{provider_id}/models` |
| **Documentos y RAG** | `POST /workspaces/{id}/documents`, `GET /documents/{doc_id}/chunks`, `POST /rag/query` |
| **Agentes y memoria** | `/workspaces/{id}/agents`, `/{agent_id}/tools/execute`, `/workspaces/{id}/memories` |
| **Chat SSE y Admin** | `POST /runs/stream`, `POST /runs/{run_id}/cancel`, `/admin/quota`, `/admin/usage`, `/admin/audit-logs` |

</details>

<details>
<summary><strong>Documentación de ingeniería, ADRs y gobernanza</strong></summary>

<br />

- **ADRs (`docs/adr/`):** `ADR-001` (Monolito modular + ARQ) · `ADR-002` (`pgvector` + RRF) · `ADR-003` (`HttpOnly` + CSRF) · `ADR-004` (`pypdf`/`python-docx`) · `ADR-005` (Cancelación Pub/Sub) · `ADR-006` (Valkey 8 BSD-3-Clause)
- **Especificación y validación:** [Expediente técnico](./docs/es/compuerta-1-expediente-tecnico.md) · [Diseño técnico](./docs/es/compuerta-2-diseno-tecnico.md) · [Validación técnica](./docs/es/compuerta-3-validacion-tecnica.md) · [Reporte piloto](./docs/validation/compuerta-3.5-piloto-tecnico.md)
- **Operación y seguridad:** [Runbook operativo](./docs/es/operacion-runbook.md) · [SECURITY.md](./SECURITY.md) · [CONTRIBUTING.md](./CONTRIBUTING.md) · [NOTICE](./NOTICE) · [CHANGELOG.md](./CHANGELOG.md)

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
<summary><strong>Estructura principal del repositorio</strong></summary>

<br />

```text
aether/
├── backend/              # API modular FastAPI (9 módulos), Worker ARQ, Alembic y pytest
├── frontend/             # React 19 + TypeScript strict + Tailwind v4 + Vitest
├── docs/
│   ├── adr/              # Architecture Decision Records (ADR-001..006)
│   ├── es/               # Documentación técnica y runbook operativo
│   ├── validation/       # Evidencia real del piloto técnico
│   ├── screenshots/      # 10 capturas Retina 2× (2880×1800)
│   ├── social-preview.*  # Tarjeta OpenGraph 1280×640 para GitHub Social Preview
│   └── *.svg             # 16 gráficos vectoriales adaptativos claro/oscuro
├── .github/              # CI/CD (ruff, mypy, pytest, tsc, vitest, Trivy, SBOM) y Dependabot
├── docker-compose.yml    # Entorno local productivo con redes segmentadas
└── SECURITY.md / NOTICE / LICENSE / CHANGELOG.md
```

</details>

---

## Decisiones de diseño y trade-offs

| Decisión | Por qué se eligió | Trade-off aceptado y mitigación |
| :--- | :--- | :--- |
| **Monolito modular FastAPI + worker ARQ** ([`ADR-001`](docs/adr/ADR-001-monolito-modular-arq.md)) | Despliegue simple y baja latencia entre dominios sin sobrecarga de RPC. | Escalado conjunto del API; mitigado moviendo ingesta y embeddings al worker ARQ. |
| **PostgreSQL 16 + `pgvector` HNSW + RRF (`k=60`)** ([`ADR-002`](docs/adr/ADR-002-postgres-pgvector-rrf.md)) | Consistencia ACID y permisos por workspace en un solo motor relacional/vectorial. | Techo de escala menor que un clúster vectorial dedicado; óptimo para cientos de miles de chunks por tenant. |
| **Valkey 8 (BSD-3-Clause) Pub/Sub para cancelación SSE** ([`ADR-005`](docs/adr/ADR-005-cancelacion-pubsub.md), [`ADR-006`](docs/adr/ADR-006-valkey-licencia-bsd.md)) | Licencia permisiva y cancelación cooperativa real en **`15.4 ms`**. | Pub/Sub es *fire-and-forget* ante reinicios; mitigado persistiendo `status=cancelled` en PostgreSQL. |
| **Agentes `default-deny` + `<retrieved_context untrusted="true">`** ([`ADR-003`](docs/adr/ADR-003-sesiones-httponly-csrf.md)) | Defensa en profundidad frente a *prompt injection* y SSRF post-DNS. | Requiere habilitar explícitamente cada herramienta; prioriza seguridad sobre automatización sin control. |

---

## Evidencia y benchmarks

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/benchmarks-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/benchmarks-light.svg" />
    <img alt="Telemetría visual de latencia y SLOs verificados en Aether" src="docs/benchmarks-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/tests-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/tests-light.svg" />
    <img alt="Resumen visual de pruebas verificadas en Aether" src="docs/tests-dark.svg" width="100%" />
  </picture>
</p>

| Suite / Verificación | Estado | Evidencia verificada |
| :--- | :---: | :--- |
| **Cancelación cooperativa (Ollama + Valkey)** | `PASÓ` | `nomic-embed-text` (`768` dim, `646.3 ms`); cancelación **`15.4 ms`** (SLO `< 500 ms`). |
| **Ingesta hostil + `pgvector` HNSW** | `PASÓ` | PDF corrupto rechazado, DOCX *zip-bomb* (`505` entradas) bloqueado, RRF aislado. |
| **Stack vivo Docker Compose + Alembic** | `PASÓ` | Migración real en **PostgreSQL 16 + `pgvector`** (`0003_agents_chat_memory_admin (head)`). |
| **E2E real + persistencia tras reinicio** | `PASÓ` | `12/12` checks en verde; `2/2` mensajes preservados tras `docker restart aether-api`. |
| **Rendimiento en vivo (`/api/v1/workspaces`)** | `PASÓ` | `avg = 4.4 ms`, **`p95 = 5.6 ms`** (SLO `< 250 ms`). |
| **Backend (`pytest`, `ruff`, `mypy --strict`)** | `PASÓ` | **`22/22` tests**, `All checks passed!`, `65` archivos sin errores de tipo. |
| **Frontend (`tsc`, `vitest`, `vite build`)** | `PASÓ` | `0` errores TypeScript, **`2/2` tests** Vitest, bundle de producción compilado. |
| **Capturas visuales Retina (`1440×900 @2x`)** | `PASÓ` | **`10` PNGs (`2880×1800`)** + **`social-preview.png` (`2560×1280 @2x`)**. |

---

## Casos de uso reales (Escenarios)

<details open>
<summary><strong>Escenario 1 — RAG híbrido 100% offline con Ollama y citas verificables</strong></summary>

```bash
curl -N -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" \
  -b cookies.txt -H "X-CSRF-Token: $CSRF" \
  -d '{
    "workspace_id": "ws_personal",
    "model": "qwen2.5:7b-instruct",
    "use_rag": true,
    "message": "¿Cómo protege Aether las sesiones y el streaming?"
  }'
```

```text
event: context
data: {"chunks": 2, "fusion": "rrf_k60", "wrapper": "<retrieved_context untrusted=\"true\">"}

event: token
data: {"delta": "Las sesiones usan Argon2id + cookies HttpOnly..."}

event: citations
data: {"sources": [{"file": "arquitectura-seguridad.pdf", "page": 3, "rrf_score": 0.0328}]}
```

</details>

<details>
<summary><strong>Escenario 2 — Cancelación cooperativa en caliente (<code>15.4 ms</code> vía Valkey 8 Pub/Sub)</strong></summary>

```bash
curl -X POST http://localhost:8000/api/v1/runs/$RUN_ID/cancel -b cookies.txt -H "X-CSRF-Token: $CSRF"
```

```text
HTTP/1.1 202 Accepted
{"run_id": "run_8f2a...", "signal": "valkey_pubsub", "latency_ms": 15.4, "db_status": "cancelled"}
```

</details>

<details>
<summary><strong>Escenario 3 — Bloqueo de archivo hostil (DOCX zip-bomb de 505 entradas)</strong></summary>

```json
HTTP/1.1 422 Unprocessable Entity
Content-Type: application/problem+json
{
  "type": "https://aether.local/errors/unsafe-archive",
  "title": "Archive limit exceeded",
  "status": 422,
  "detail": "DOCX archive rejected: 505 entries exceed safe ingestion limit."
}
```

</details>

<details>
<summary><strong>Escenario 4 — Agente <code>default-deny</code> intentando herramienta no autorizada</strong></summary>

```json
HTTP/1.1 403 Forbidden
Content-Type: application/problem+json
{
  "type": "https://aether.local/errors/tool-denied",
  "title": "Tool execution denied by policy",
  "status": 403,
  "detail": "Agent policy is default-deny; tool 'http_fetch' is not granted for this role."
}
```

</details>

---

## Inicio rápido

```bash
# 1. Variables de entorno y stack completo
cp .env.example .env
docker compose up -d --build

# 2. Migraciones Alembic (PostgreSQL 16 + pgvector)
docker exec aether-api alembic upgrade head

# 3. Ollama local opcional (Apache-2.0)
docker compose --profile local-ai up -d ollama
```

---

## Roadmap

| Versión | Estado | Hitos principales |
| :--- | :---: | :--- |
| **`v0.1.0`** | Completado | 9 módulos funcionales, Docker Compose, SVGs adaptativos y base E2E. |
| **`v0.2.0`** | Actual | Orquestador real con `CircuitBreaker`, `/metrics` Prometheus, Markdown + citas inline `[1]`, **Run Trace Inspector**, UI pulida `v0.2.0`, SVGs flagship y `social-preview.png`. |
| **`v1.0.0`** | Próximo | Vectorización nativa `pgvector` en worker ARQ, evaluación RAG automatizada y Terraform cloud de referencia. |

## Licencia

Distribuido bajo licencia **MIT**. Consulta [LICENSE](LICENSE), [NOTICE](NOTICE) y [SECURITY.md](SECURITY.md).

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/footer-light.svg" />
    <img alt="Aether — Modular AI Observatory by Design" src="docs/footer-dark.svg" width="100%" />
  </picture>
  <br />
  <a href="#top"><sub>↑ Volver arriba</sub></a>
</div>
