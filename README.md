<a id="top"></a>
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/banner-light.svg" />
    <img alt="Aether — Ecosistema modular de inteligencia artificial" src="docs/banner-dark.svg" width="100%" />
  </picture>

  <br />

  <p>
    <strong>Español</strong> · <a href="README.en.md">English</a>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+" />
    <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/PostgreSQL-16%20%2B%20pgvector-336791?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL 16 + pgvector" />
    <img src="https://img.shields.io/badge/Valkey-8%20(BSD--3)-38BDF8?style=flat-square" alt="Valkey 8 BSD-3" />
    <img src="https://img.shields.io/badge/React-19-2563EB?style=flat-square&logo=react&logoColor=white" alt="React 19" />
    <img src="https://img.shields.io/badge/Ollama-Apache--2.0%20Models-111827?style=flat-square" alt="Ollama Apache-2.0 Models" />
    <a href="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml"><img src="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
    <img src="https://img.shields.io/badge/Backend%20Tests-22%2F22%20passing-10B981?style=flat-square" alt="Backend tests passing" />
    <img src="https://img.shields.io/badge/Live%20E2E-12%2F12%20passing-10B981?style=flat-square" alt="Live E2E passing" />
    <img src="https://img.shields.io/badge/Vitest-2%2F2%20passing-10B981?style=flat-square" alt="Vitest passing" />
    <img src="https://img.shields.io/badge/License-MIT-3B82F6?style=flat-square" alt="MIT License" />
  </p>

  <p>
    <a href="#propósito-y-visión"><strong>Propósito</strong></a> ·
    <a href="#casos-de-uso"><strong>Casos de uso</strong></a> ·
    <a href="#comparativa"><strong>Ventajas</strong></a> ·
    <a href="#recorrido-visual"><strong>Recorrido</strong></a> ·
    <a href="#evidencia-real-de-pruebas"><strong>Evidencia real</strong></a> ·
    <a href="#módulos-y-capacidades"><strong>Módulos</strong></a> ·
    <a href="#arquitectura"><strong>Arquitectura</strong></a> ·
    <a href="#desarrollo-local"><strong>Desarrollo</strong></a>
  </p>

  <p align="center">
    <sub>
      <strong>Aether</strong> unifica modelos locales (<strong>Ollama</strong>) y proveedores externos (<strong>OpenAI-compatible</strong>, <strong>Anthropic</strong> y <strong>Google Gemini</strong>), agentes con permisos <strong><em>default-deny</em></strong>, ingestión segura de documentos y <strong>RAG híbrido con citas verificables</strong> — todo sobre espacios de trabajo aislados y operación reproducible.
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

## Propósito y visión

Trabajar con IA en producción suele fragmentarse entre interfaces desconectadas, API keys expuestas, respuestas sin fuentes trazables y agentes con permisos excesivos. **Aether** integra todo el ciclo de vida en una plataforma **segura desde el diseño, auditable y lista para uso real**, guiada por cuatro decisiones clave:

1. **Multi-proveedor sin lock-in:** opera **100% local con Ollama** (pesos `qwen2.5` y `nomic-embed-text` bajo **Apache-2.0**) o conecta OpenAI-compatible, Anthropic y Google Gemini bajo un mismo contrato `BaseModelAdapter` con *circuit breaker*.
2. **RAG híbrido verificable:** almacena datos relacionales y vectores en una sola fuente transaccional (**PostgreSQL 16 + `pgvector` HNSW**), combinando similitud coseno y ranking léxico con **Reciprocal Rank Fusion (RRF, `k=60`)**.
3. **Defensa activa OWASP LLM Top 10:** fragmentos RAG encapsulados en `<retrieved_context untrusted="true">`, política *default-deny* por agente y por rol, evaluador AST seguro para `calculator` (sin `eval()`) y validación anti-*zip-bomb* en DOCX.
4. **Identidad editorial y accesibilidad real:** interfaz clara/oscura por tokens semánticos propios (WCAG 2.1 AA), *Liquid Glass* selectivo y los **8 estados operativos** obligatorios.

> [!TIP]
> **Seguridad desde el primer píxel:** Ninguna API key se devuelve descifrada (`KeyVault` **AES-256-GCM** con rotación de `key_id` y máscara `sk-...abcd`). Las URLs de proveedores externos pasan por bloqueo **SSRF post-DNS** rechazando rangos privados, *loopback* y metadata cloud (`169.254.169.254`).

---

## Casos de uso

<table>
  <tr>
    <td width="50%">
      <strong>Ingeniería de IA y plataforma</strong><br />
      <sub>Conecta Ollama local y proveedores cloud, registra modelos con límites FinOps y supervisa latencia, consumo de tokens y cancelación cooperativa.</sub>
    </td>
    <td width="50%">
      <strong>Equipos de conocimiento y RAG</strong><br />
      <sub>Carga PDF, MD, TXT y DOCX en colecciones aisladas y consulta con respuestas trazables hacia el documento, página y extracto exacto.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <strong>Seguridad y AppSec</strong><br />
      <sub>Aplica RBAC estricto por espacio (<code>workspace_admin</code>, <code>member</code>, <code>viewer</code>), bloquea herramientas no autorizadas y audita cada evento en UTC.</sub>
    </td>
    <td width="50%">
      <strong>Operación soberana (USD 0 en local)</strong><br />
      <sub>Despliega el stack completo con Docker Compose, <strong>Valkey 8 (BSD-3-Clause)</strong> y modelos locales Apache-2.0 sin depender de APIs comerciales.</sub>
    </td>
  </tr>
</table>

---

## Comparativa

| Capacidad | **Aether** | Interfaces aisladas / demos RAG |
| :--- | :---: | :---: |
| **Modelos locales + 3 proveedores cloud** | ✓ Ollama, OpenAI-compat, Anthropic y Gemini | ~ Atado a un solo proveedor |
| **Cancelación real de streaming** | ✓ Pub/Sub + `asyncio.Event` (**`15.4 ms`** medidos) | ~ Solo corta el navegador |
| **Citas RAG verificables** | ✓ Panel lateral con archivo, página y extracto | ✗ Texto sin fuente comprobable |
| **Defensa *prompt injection* y archivos hostiles** | ✓ Contexto `untrusted` + anti-*zip-bomb* + *magic bytes* | ✗ Carga directa sin validar |
| **Agentes con permisos *default-deny*** | ✓ Doble barrera agente + rol + auditoría | ~ Acceso irrestricto a herramientas |
| **Licencia limpia en cola/caché** | ✓ **Valkey 8 (BSD-3-Clause)** | ~ Redis 7.4+ (RSALv2/SSPLv1) |
| **Errores estandarizados** | ✓ **RFC 9457** (`application/problem+json`) | ~ Mensajes heterogéneos |

---

## Recorrido visual

### Acceso Zero-Trust con paridad Claro / Oscuro

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/02-auth-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/01-auth-light.png" />
    <img alt="Pantalla de Login y Registro de Aether con sesiones HttpOnly y CSRF" src="docs/screenshots/02-auth-dark.png" width="100%" />
  </picture>
</p>

### Paleta de comandos `⌘K` (Liquid Glass)

<p align="center">
  <img src="docs/screenshots/10-command-palette-dark.png" alt="Paleta de comandos ⌘K de Aether en Liquid Glass" width="100%" />
</p>

Capturas reales **Retina `2×` (`2880×1800`)** tomadas con **Playwright (Chromium)** sobre el stack vivo en **Docker Compose** (`nginx` → `FastAPI` → `PostgreSQL 16` + `Valkey 8`):

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/05-documents-light.png" alt="Módulo de Documentos y Colecciones RAG con fragmentos expandidos" width="100%" />
      <br />
      <sub><strong>Documentos y Colecciones</strong> — Zona <em>drag-and-drop</em>, badges por formato e inspección real de <code>chunks</code> indexados.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/06-agents-dark.png" alt="Módulo de Agentes con probador default-deny en vivo" width="100%" />
      <br />
      <sub><strong>Agentes y permisos</strong> — Tool runner en vivo demostrando bloqueo real <code>403 Default-Deny</code>.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/07-providers-light.png" alt="Configuración multi-proveedor en Aether con claves enmascaradas" width="100%" />
      <br />
      <sub><strong>Modelos y Proveedores</strong> — Ollama local, OpenAI-compatible, Anthropic y Gemini; claves cifradas (<code>sk-...abcd</code>).</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/08-memory-dark.png" alt="Módulo de Memoria persistente con búsqueda en tiempo real" width="100%" />
      <br />
      <sub><strong>Memoria persistente</strong> — Fichas con filtro en vivo, <code>scope</code>, fecha localizada y borrado definitivo.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/09-admin-dark.png" alt="Panel de Administración, barra de cuota FinOps y auditoría" width="100%" />
      <br />
      <sub><strong>Administración y Auditoría</strong> — Barra FinOps, KPIs <code>tabular-nums</code> y filtros por tipo de evento.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/04-chat-rag-light.png" alt="Chat RAG de Aether en modo claro con citas verificables" width="100%" />
      <br />
      <sub><strong>Chat RAG (Modo Claro)</strong> — Tema calibrado WCAG 2.1 AA con citas verificables y <em>prompt starters</em>.</sub>
    </td>
  </tr>
</table>

---

## Evidencia real de pruebas

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/tests-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/tests-light.svg" />
    <img alt="Resumen visual de pruebas reales verificadas en Aether" src="docs/tests-dark.svg" width="100%" />
  </picture>
</p>

| Suite / Verificación | Estado | Evidencia verificada |
| :--- | :---: | :--- |
| **Piloto 3.5 — P1 (Ollama + Valkey Pub/Sub)** | `PASÓ` | `nomic-embed-text` (`768` dim, `646.3 ms`); cancelación **`15.4 ms`** (SLO `< 500 ms`). |
| **Piloto 3.5 — P2 (Docs hostiles + `pgvector`)** | `PASÓ` | PDF corrupto rechazado, DOCX *zip-bomb* (`505` entradas) bloqueado, HNSW + RRF aislado. |
| **Stack vivo Docker Compose + Alembic** | `PASÓ` | Migración real en **PostgreSQL 16 + `pgvector`** (`0003_agents_chat_memory_admin (head)`). |
| **E2E real + persistencia tras reinicio** | `PASÓ` | `12/12` checks en verde; `2/2` mensajes preservados tras `docker restart aether-api`. |
| **Rendimiento en vivo (`/api/v1/workspaces`)** | `PASÓ` | `avg = 4.4 ms`, **`p95 = 5.6 ms`** (SLO `< 250 ms`). |
| **Backend (`pytest`, `ruff`, `mypy --strict`)** | `PASÓ` | **`22/22` tests**, `All checks passed!`, `65` archivos sin errores de tipo. |
| **Frontend (`tsc`, `vitest`, `vite build`)** | `PASÓ` | `0` errores TypeScript, **`2/2` tests** Vitest, bundle de producción compilado. |
| **Playwright E2E visual (`1440×900 @2x`)** | `PASÓ` | **`10` capturas PNG sin pérdida (`2880×1800`)** incluyendo citas RAG, chunks, `403` y `⌘K`. |

---

## Módulos y capacidades

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/modules-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/modules-light.svg" />
    <img alt="Mapa de los 9 módulos funcionales de Aether" src="docs/modules-dark.svg" width="100%" />
  </picture>
</p>

1. **Identidad:** Argon2id, JWT corto (`15 min`), Refresh opaco rotatorio en cookie `HttpOnly` y **CSRF *double-submit***.
2. **Conversaciones:** chats persistentes, streaming **SSE** y cancelación cooperativa en vivo.
3. **Modelos y Proveedores:** adaptadores para **Ollama**, **OpenAI-compatible**, **Anthropic** y **Google Gemini** con *circuit breaker*.
4. **Agentes:** prompts versionados (`prompt_version`) y 6 herramientas seguras bajo política *default-deny*.
5. **Documentos:** carga segura de **PDF, MD, TXT y DOCX** (límite `25 MB`, *magic bytes*, anti-*zip-bomb* `500` entradas / `50 MB`).
6. **RAG Híbrido:** `pgvector` HNSW + ranking léxico con **RRF (`k=60`)** y citas verificables.
7. **Memoria:** memoria persistente configurable por usuario/espacio con inspección y borrado definitivo.
8. **Espacios:** proyectos, carpetas y colecciones con aislamiento estricto por `workspace_id` y RBAC.
9. **Administración:** cuotas FinOps (`429` RFC 9457), resumen de consumo y `audit_logs` en UTC.

---

## Arquitectura

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Flujo de ejecución de Aether en 4 etapas" src="docs/workflow-dark.svg" width="100%" />
  </picture>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/divider-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/divider-light.svg" />
  <img alt="" src="docs/divider-dark.svg" width="100%" />
</picture>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/palette-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/palette-light.svg" />
    <img alt="Tokens de color Aether" src="docs/palette-dark.svg" width="100%" />
  </picture>
</p>

<details>
<summary><strong>Endpoints principales y eventos SSE (`/api/v1`)</strong></summary>

<br />

| Área | Rutas |
| :--- | :--- |
| **Salud y contratos** | `GET /api/v1/health`, `GET /api/v1/health/ready`, `GET /api/v1/openapi.json` |
| **Auth y sesiones** | `POST /api/v1/auth/register`, `POST /login`, `POST /refresh`, `POST /logout`, `GET /me` |
| **Espacios y RBAC** | `/api/v1/workspaces`, `/{id}/members`, `/{id}/folders`, `/{id}/collections` |
| **Proveedores y modelos** | `/api/v1/workspaces/{id}/providers`, `/{provider_id}/models` |
| **Documentos y RAG** | `POST /workspaces/{id}/documents`, `GET /documents/{doc_id}/chunks`, `POST /rag/query` |
| **Agentes y memoria** | `/workspaces/{id}/agents`, `/{agent_id}/tools/execute`, `/workspaces/{id}/memories` |
| **Chat SSE y Admin** | `POST /runs/stream`, `POST /runs/{run_id}/cancel`, `/admin/quota`, `/admin/usage`, `/admin/audit-logs` |

</details>

<details>
<summary><strong>Compuertas de ingeniería, ADRs y gobernanza</strong></summary>

<br />

- **Compuertas aprobadas:** [Compuerta 1](./docs/es/compuerta-1-expediente-tecnico.md) · [Compuerta 2](./docs/es/compuerta-2-diseno-tecnico.md) · [Compuerta 3](./docs/es/compuerta-3-validacion-tecnica.md) · [Piloto 3.5](./docs/validation/compuerta-3.5-piloto-tecnico.md)
- **ADRs (`docs/adr/`):** `ADR-001` (Monolito modular + ARQ) · `ADR-002` (`pgvector` + RRF) · `ADR-003` (`HttpOnly` + CSRF) · `ADR-004` (`pypdf`/`python-docx`) · `ADR-005` (Cancelación Pub/Sub) · `ADR-006` (Valkey 8 BSD-3-Clause)
- **Operación y seguridad:** [Runbook de operación](./docs/es/operacion-runbook.md) · [SECURITY.md](./SECURITY.md) · [NOTICE](./NOTICE) · [CHANGELOG.md](./CHANGELOG.md)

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
│   ├── es/               # Compuertas 1–3 y Runbook operativo
│   ├── validation/       # Evidencia real del Piloto Técnico 3.5
│   ├── screenshots/      # 8 capturas reales Retina 2× (2880×1800)
│   └── *.svg             # 14 gráficos vectoriales adaptativos claro/oscuro
├── .github/              # CI/CD (ruff, mypy, pytest, tsc, vitest, Trivy, SBOM) y Dependabot
├── docker-compose.yml    # Entorno local productivo con redes segmentadas
└── SECURITY.md / NOTICE / LICENSE / CHANGELOG.md
```

</details>

---

## Roadmap

| Versión | Estado | Hitos principales |
| :--- | :---: | :--- |
| **`v0.1.0`** | Completado | 9 módulos funcionales, Compuertas 1–3.5, Docker Compose, 16 SVGs y 10 capturas Retina 2×. |
| **`v0.2.0`** | Completado | Orquestador real con `CircuitBreaker`, `/metrics` Prometheus, Markdown + Copiar, citas inline `[1]`, **Run Trace Inspector**, CRUD/Export `.md` y plantillas OSS. |
| **`v1.0.0`** | Próximo | Vectorización nativa `pgvector` en worker ARQ, evaluación RAG automatizada y despliegue cloud de referencia con Terraform. |

## Desarrollo local

```bash
# 1. Variables de entorno y stack completo
cp .env.example .env
docker compose up -d --build

# 2. Migraciones Alembic (PostgreSQL 16 + pgvector)
docker exec aether-api alembic upgrade head

# 3. Ollama local opcional (Apache-2.0)
docker compose --profile local-ai up -d ollama
```

## Licencia

Distribuido bajo licencia **MIT**. Consulta [LICENSE](LICENSE), [NOTICE](NOTICE) y [SECURITY.md](SECURITY.md).

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/footer-light.svg" />
    <img alt="Aether — Modular AI Ecosystem by Design" src="docs/footer-dark.svg" width="100%" />
  </picture>
  <br />
  <a href="#top"><sub>↑ Volver arriba</sub></a>
</div>
