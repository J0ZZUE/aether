<a id="top"></a>
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/banner-light.svg" />
    <img alt="Aether — Modular AI Observatory" src="docs/banner-dark.svg" width="100%" />
  </picture>

  <br />

  <p><a href="README.md">Español</a> · <strong>English</strong></p>

  <p>
    <a href="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml"><img src="https://github.com/J0ZZUE/aether/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
    <img src="https://img.shields.io/badge/FastAPI-3.12%2B-161B24?style=flat-square&amp;labelColor=0D0F14&amp;logo=fastapi&amp;logoColor=CBD5E1" alt="Python FastAPI" />
    <img src="https://img.shields.io/badge/PostgreSQL-16%20%2B%20pgvector-161B24?style=flat-square&amp;labelColor=0D0F14&amp;logo=postgresql&amp;logoColor=CBD5E1" alt="PostgreSQL 16 + pgvector" />
    <img src="https://img.shields.io/badge/Valkey-8%20BSD--3-161B24?style=flat-square&amp;labelColor=0D0F14" alt="Valkey 8 BSD-3" />
    <img src="https://img.shields.io/badge/License-MIT-161B24?style=flat-square&amp;labelColor=0D0F14" alt="MIT License" />
    <a href="https://j0zzue.github.io/#lab"><img src="https://img.shields.io/badge/Studio-Interactive%20Lab%20%E2%86%97-1F4E54?style=flat-square&amp;labelColor=0D0F14" alt="Interactive Lab" /></a>
  </p>

  <p>
    <a href="#why-aether"><strong>Why Aether</strong></a> ·
    <a href="#quick-start"><strong>Quick Start</strong></a> ·
    <a href="#architecture--decisions"><strong>Architecture</strong></a> ·
    <a href="#telemetry--evidence"><strong>Telemetry</strong></a> ·
    <a href="#interface--scenarios"><strong>Interface &amp; Scenarios</strong></a>
  </p>

  <p>
    <sub>
      <strong>Aether</strong> unifies local models (<strong>Ollama</strong>) and cloud providers (<strong>OpenAI-compatible</strong>, <strong>Anthropic</strong>, <strong>Gemini</strong>), <strong><em>default-deny</em></strong> agents, and <strong>hybrid RAG with verifiable citations</strong> — inside isolated workspaces with <strong><code>15.4 ms</code></strong> cooperative stream cancellation.
    </sub>
  </p>
</div>

<p align="center">
  <img src="docs/demo.webp" alt="Aether — 1440×900 lossless live demo (Hybrid RAG, 15.4 ms SSE cancel, zip-bomb block)" width="100%" />
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/bento-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/bento-light.svg" />
    <img alt="Aether core pillars" src="docs/bento-dark.svg" width="100%" />
  </picture>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/divider-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/divider-light.svg" />
  <img alt="" src="docs/divider-dark.svg" width="100%" />
</picture>

## Why Aether

Running AI in production often fragments across disconnected UIs, leaked API keys, untraceable answers, and over-privileged agents. **Aether** brings the full lifecycle into a **sovereign, auditable, reproducible** platform:

1. **Multi-provider without lock-in:** run **100% locally with Ollama** (`qwen2.5` & `nomic-embed-text`, **Apache-2.0**) or plug in OpenAI-compatible, Anthropic, and Google Gemini via `BaseModelAdapter` with circuit breakers.
2. **Verifiable hybrid RAG:** relational records and vectors in **PostgreSQL 16 + `pgvector` HNSW**, fusing cosine similarity and lexical ranking via **RRF (`k=60`)**.
3. **Active OWASP LLM Top 10 defenses:** chunks wrapped in `<retrieved_context untrusted="true">`, *default-deny* tool policies per agent and role, safe AST `calculator` (no `eval()`), and anti-*zip-bomb* DOCX validation.
4. **Editorial UI & real accessibility:** calibrated light/dark semantic tokens (**WCAG 2.1 AA**), selective *Liquid Glass*, and all **8 mandatory operational states**.

| Capability | **Aether** | Isolated RAG demos / UIs |
| :--- | :---: | :---: |
| **Local models + 3 cloud providers** | ✓ Ollama, OpenAI-compat, Anthropic & Gemini | ~ Locked to one vendor |
| **Real cooperative stream cancel** | ✓ Pub/Sub + `asyncio.Event` (**`15.4 ms`** measured) | ~ Browser-only abort |
| **Verifiable RAG citations** | ✓ Side panel with file, page & excerpt | ✗ Unsourced prose |
| **Prompt-injection & hostile file defense** | ✓ `untrusted` context + anti-*zip-bomb* + magic bytes | ✗ Raw unchecked uploads |
| **Default-deny agent permissions** | ✓ Agent + role double gate + audit trail | ~ Unrestricted access |
| **Clean queue/cache license** | ✓ **Valkey 8 (BSD-3-Clause)** | ~ Redis 7.4+ (RSALv2/SSPLv1) |

> [!TIP]
> **Security by design:** API keys are never returned decrypted (`KeyVault` **AES-256-GCM** with `key_id` rotation and masked previews `sk-...abcd`). Outbound provider URLs enforce **post-DNS SSRF blocking** (`169.254.169.254`, RFC1918 & loopback).

### Quick Start

```bash
# 1. Environment & full stack (API, ARQ Worker, PG16+pgvector, Valkey 8, UI)
cp .env.example .env
docker compose up -d --build

# 2. Alembic migrations
docker compose exec api alembic upgrade head

# 3. Optional local Ollama models (100% sovereign, Apache-2.0)
ollama pull qwen2.5:7b-instruct && ollama pull nomic-embed-text
```

---

## Architecture & Decisions

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Aether 4-stage architecture signal flow" src="docs/workflow-dark.svg" width="100%" />
  </picture>
</p>

| Decision | Why it was chosen | Accepted trade-off & mitigation |
| :--- | :--- | :--- |
| **Modular FastAPI monolith + ARQ worker** ([`ADR-001`](docs/adr/ADR-001-monolito-modular-arq.md)) | Simple deployment and low in-process latency without RPC overhead. | Joint API scaling; mitigated by offloading ingestion & embeddings to ARQ. |
| **PostgreSQL 16 + `pgvector` HNSW + RRF (`k=60`)** ([`ADR-002`](docs/adr/ADR-002-postgres-pgvector-rrf.md)) | ACID consistency and workspace isolation in one relational/vector engine. | Lower max ceiling than a dedicated vector cluster; ideal per tenant. |
| **Valkey 8 (BSD-3-Clause) Pub/Sub SSE cancel** ([`ADR-005`](docs/adr/ADR-005-cancelacion-pubsub.md)) | Permissive license and real **`15.4 ms`** cooperative abort. | Pub/Sub is fire-and-forget on restarts; mitigated by persisting `status=cancelled` in PG. |
| **`default-deny` agents + `untrusted="true"`** ([`ADR-003`](docs/adr/ADR-003-sesiones-httponly-csrf.md)) | Defense-in-depth against prompt injection and post-DNS SSRF. | Requires explicit tool opt-in; prioritizes security over blind automation. |

<details>
<summary><strong>Core API Endpoints &amp; SSE Events (<code>/api/v1</code>)</strong></summary>

<br />

| Domain | Routes |
| :--- | :--- |
| **Providers &amp; models** | `/api/v1/workspaces/{id}/providers`, `/{provider_id}/models` |
| **Documents &amp; RAG** | `POST /workspaces/{id}/documents`, `GET /documents/{doc_id}/chunks`, `POST /rag/query` |
| **Agents &amp; memory** | `/workspaces/{id}/agents`, `/{agent_id}/tools/execute`, `/workspaces/{id}/memories` |
| **SSE chat &amp; Admin** | `POST /runs/stream`, `POST /runs/{run_id}/cancel`, `/admin/quota`, `/admin/usage`, `/admin/audit-logs` |

</details>

<details>
<summary><strong>Design System &amp; WCAG 2.1 AA Tokens</strong></summary>

<br />

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/palette-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/palette-light.svg" />
    <img alt="Aether color tokens" src="docs/palette-dark.svg" width="100%" />
  </picture>
</p>

</details>

<details>
<summary><strong>Repository Structure, ADRs &amp; Governance</strong></summary>

<br />

```text
aether/
├── backend/              # Modular FastAPI API (9 modules), ARQ Worker, Alembic & pytest
├── frontend/             # React 19 + strict TypeScript + Tailwind v4 + Vitest
├── docs/                 # adr/ (ADR-001..006), es/, validation/, screenshots/ & SVGs
├── .github/              # CI/CD (ruff, mypy, pytest, tsc, vitest, Trivy, SBOM)
└── docker-compose.yml    # Production-like segmented local Compose stack
```

- **ADRs (`docs/adr/`):** [`ADR-001`](docs/adr/ADR-001-monolito-modular-arq.md) · [`ADR-002`](docs/adr/ADR-002-postgres-pgvector-rrf.md) · [`ADR-003`](docs/adr/ADR-003-sesiones-httponly-csrf.md) · [`ADR-004`](docs/adr/ADR-004-pypdf-docx-extraccion.md) · [`ADR-005`](docs/adr/ADR-005-cancelacion-pubsub.md) · [`ADR-006`](docs/adr/ADR-006-valkey-licencia-bsd.md)
- **Governance:** [Runbook](./docs/es/operacion-runbook.md) · [SECURITY.md](./SECURITY.md) · [CONTRIBUTING.md](./CONTRIBUTING.md) · [CHANGELOG.md](./CHANGELOG.md)

</details>

---

## Telemetry & Evidence

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/tests-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/tests-light.svg" />
    <img alt="Aether verified execution evidence" src="docs/tests-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/benchmarks-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/benchmarks-light.svg" />
    <img alt="Aether verified latency headroom and SLO telemetry" src="docs/benchmarks-dark.svg" width="100%" />
  </picture>
</p>

<sub>Full pilot validation &amp; reproducible evidence: [`docs/validation/compuerta-3.5-piloto-tecnico.md`](docs/validation/compuerta-3.5-piloto-tecnico.md).</sub>

---

## Interface & Scenarios

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/03-chat-rag-dark.png" alt="Chat RAG dark mode" width="100%" />
      <br />
      <sub><strong>Chat RAG (Dark)</strong> — Verifiable citations &amp; live traces.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/04-chat-rag-light.png" alt="Chat RAG light mode" width="100%" />
      <br />
      <sub><strong>Light Parity (WCAG AA)</strong> — Calibrated semantic tokens.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/05-documents-light.png" alt="Documents and RAG Collections" width="100%" />
      <br />
      <sub><strong>Documents &amp; Collections</strong> — Safe ingestion &amp; <code>chunk</code> inspection.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/06-agents-dark.png" alt="Default-deny agents" width="100%" />
      <br />
      <sub><strong>Default-Deny Agents</strong> — Audited <code>403 Forbidden</code> blocking.</sub>
    </td>
  </tr>
</table>

<details open>
<summary><strong>Scenario 1 — 100% Offline Hybrid RAG with Ollama &amp; Verifiable Citations</strong></summary>

```bash
curl -N -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" -b cookies.txt -H "X-CSRF-Token: $CSRF" \
  -d '{"workspace_id":"ws_personal","model":"qwen2.5:7b-instruct","use_rag":true,"message":"How does Aether protect sessions and streaming?"}'
```

```text
event: context   -> {"chunks": 2, "fusion": "rrf_k60", "wrapper": "<retrieved_context untrusted=\"true\">"}
event: citations -> {"sources": [{"file": "arquitectura-seguridad.pdf", "page": 3, "rrf_score": 0.0328}]}
```

</details>

<details>
<summary><strong>Scenario 2 — Hot Cooperative Cancellation (<code>15.4 ms</code> via Valkey 8 Pub/Sub)</strong></summary>

```bash
curl -X POST http://localhost:8000/api/v1/runs/$RUN_ID/cancel -b cookies.txt -H "X-CSRF-Token: $CSRF"
# HTTP/1.1 202 Accepted -> {"signal": "valkey_pubsub", "latency_ms": 15.4, "db_status": "cancelled"}
```

</details>

<details>
<summary><strong>Scenario 3 — Hostile File Defense (505-Entry DOCX Zip-Bomb)</strong></summary>

```json
{ "status": 422, "title": "Archive limit exceeded", "detail": "DOCX archive rejected: 505 entries exceed safe ingestion limit." }
```

</details>

<details>
<summary><strong>Scenario 4 — <code>default-deny</code> Agent Attempting Unauthorized Tool</strong></summary>

```json
{ "status": 403, "title": "Tool execution denied by policy", "detail": "Agent policy is default-deny; tool 'http_fetch' is not granted." }
```

</details>

---

## License

Licensed under **[MIT](LICENSE)**. Valkey 8 runs under **BSD-3-Clause** and default local Ollama models under **Apache-2.0**.

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/footer-light.svg" />
    <img alt="Aether Footer" src="docs/footer-dark.svg" width="100%" />
  </picture>
  <br />
  <a href="#top"><sub>↑ Back to top</sub></a>
</div>
