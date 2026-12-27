<a id="top"></a>
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/banner-light.svg" />
    <img alt="Aether — Modular AI Observatory" src="docs/banner-dark.svg" width="100%" />
  </picture>

  <br />

  <p>
    <a href="README.md">Español</a> · <strong>English</strong>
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
    <a href="#why-aether"><strong>Why Aether</strong></a> ·
    <a href="#visual-tour"><strong>Visual Tour</strong></a> ·
    <a href="#architecture-and-modules"><strong>Architecture</strong></a> ·
    <a href="#evidence-and-benchmarks"><strong>Evidence</strong></a> ·
    <a href="#quick-start"><strong>Quick Start</strong></a> ·
    <a href="#roadmap"><strong>Roadmap</strong></a>
  </p>

  <p align="center">
    <sub>
      <strong>Aether</strong> unifies local models (<strong>Ollama</strong>) and cloud providers (<strong>OpenAI-compatible</strong>, <strong>Anthropic</strong>, <strong>Google Gemini</strong>), <strong><em>default-deny</em></strong> permissioned agents, secure document ingestion, and <strong>hybrid RAG with verifiable citations</strong> — inside isolated workspaces with reproducible local operation.
    </sub>
  </p>
</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/03-chat-rag-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/04-chat-rag-light.png" />
    <img alt="Aether Chat RAG main workspace with live verifiable citations" src="docs/screenshots/03-chat-rag-dark.png" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/bento-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/bento-light.svg" />
    <img alt="Aether core pillars" src="docs/bento-dark.svg" width="100%" />
  </picture>
</p>

<br />
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/divider-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/divider-light.svg" />
  <img alt="" src="docs/divider-dark.svg" width="100%" />
</picture>

## Why Aether

Running AI in production often fragments across disconnected UIs, leaked API keys, untraceable answers, and over-privileged agents. **Aether** brings the full lifecycle into a **sovereign, auditable, production-ready** platform:

1. **Multi-provider without lock-in:** run **100% locally with Ollama** (`qwen2.5` & `nomic-embed-text`, **Apache-2.0**) or plug in OpenAI-compatible, Anthropic, and Google Gemini via a unified `BaseModelAdapter` with circuit breakers.
2. **Verifiable hybrid RAG:** store relational records and vectors in **PostgreSQL 16 + `pgvector` HNSW**, fusing cosine similarity and lexical ranking with **Reciprocal Rank Fusion (RRF, `k=60`)**.
3. **Active OWASP LLM Top 10 defenses:** RAG chunks wrapped in `<retrieved_context untrusted="true">`, *default-deny* tool policies per agent and role, safe AST `calculator` (no `eval()`), and anti-*zip-bomb* DOCX validation.
4. **Editorial UI & real accessibility:** calibrated light/dark semantic tokens (**WCAG 2.1 AA**), selective *Liquid Glass*, and all **8 mandatory operational states**.

| Capability | **Aether** | Isolated RAG demos / UIs |
| :--- | :---: | :---: |
| **Local models + 3 cloud providers** | ✓ Ollama, OpenAI-compat, Anthropic & Gemini | ~ Locked to one vendor |
| **Real cooperative stream cancel** | ✓ Pub/Sub + `asyncio.Event` (**`15.4 ms`** measured) | ~ Browser-only abort |
| **Verifiable RAG citations** | ✓ Side panel with file, page & excerpt | ✗ Unsourced prose |
| **Prompt-injection & hostile file defense** | ✓ `untrusted` context + anti-*zip-bomb* + magic bytes | ✗ Raw unchecked uploads |
| **Default-deny agent permissions** | ✓ Agent + role double gate + audit trail | ~ Unrestricted tool access |
| **Clean queue/cache license** | ✓ **Valkey 8 (BSD-3-Clause)** | ~ Redis 7.4+ (RSALv2/SSPLv1) |
| **Standardized API errors** | ✓ **RFC 9457** (`application/problem+json`) | ~ Ad-hoc payloads |

> [!TIP]
> **Security by design:** API keys are never returned decrypted (`KeyVault` **AES-256-GCM** with `key_id` rotation and masked previews `sk-...abcd`). Outbound provider URLs enforce **post-DNS SSRF blocking** against private ranges, loopback, and cloud metadata (`169.254.169.254`).

---

## Visual Tour

<p align="center">
  <img src="docs/demo.webp" alt="Aether 24-bit live test walkthrough (Hybrid RAG, 15.4 ms SSE cancel, anti-zip-bomb)" width="100%" />
</p>

### Zero-Trust Access (Light / Dark Parity)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/02-auth-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/screenshots/01-auth-light.png" />
    <img alt="Aether Login and Register screen with HttpOnly cookies and CSRF" src="docs/screenshots/02-auth-dark.png" width="100%" />
  </picture>
</p>

### Command Palette `⌘K` (Liquid Glass)

<p align="center">
  <img src="docs/screenshots/10-command-palette-dark.png" alt="Aether ⌘K Command Palette in Liquid Glass" width="100%" />
</p>

**Retina `2×` (`2880×1800`)** screenshots of the real `v0.2.0` UI with **Light / Dark parity**:

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/05-documents-light.png" alt="Aether Documents and RAG Collections" width="100%" />
      <br />
      <sub><strong>Documents &amp; Collections</strong> — Drag-and-drop ingestion, format badges, and indexed <code>chunk</code> inspection.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/06-agents-dark.png" alt="Aether Agents with default-deny policy" width="100%" />
      <br />
      <sub><strong>Agents &amp; Permissions</strong> — Live tool runner demonstrating real <code>403 Default-Deny</code> enforcement.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/07-providers-light.png" alt="Aether multi-provider configuration" width="100%" />
      <br />
      <sub><strong>Models &amp; Providers</strong> — Local Ollama, OpenAI-compatible, Anthropic &amp; Gemini; masked keys (<code>sk-...abcd</code>).</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/08-memory-dark.png" alt="Aether persistent memory" width="100%" />
      <br />
      <sub><strong>Persistent Memory</strong> — Live search filter, <code>scope</code> badges, localized dates, and permanent deletion.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/09-admin-dark.png" alt="Aether Administration, FinOps quota and audit logs" width="100%" />
      <br />
      <sub><strong>Administration &amp; Audit</strong> — FinOps quota bar, <code>tabular-nums</code> KPIs, and event-type filters.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/04-chat-rag-light.png" alt="Aether Chat RAG in light mode with verifiable citations" width="100%" />
      <br />
      <sub><strong>Chat RAG (Light Mode)</strong> — WCAG 2.1 AA calibrated theme with verifiable citations and Markdown blocks.</sub>
    </td>
  </tr>
</table>

---

## Architecture and Modules

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Aether 4-stage architecture signal flow" src="docs/workflow-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Aether 4-stage execution workflow" src="docs/workflow-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/modules-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/modules-light.svg" />
    <img alt="Aether 9 modular domains map" src="docs/modules-dark.svg" width="100%" />
  </picture>
</p>

<details>
<summary><strong>Core API Endpoints &amp; SSE Events (<code>/api/v1</code>)</strong></summary>

<br />

| Area | Routes |
| :--- | :--- |
| **Health &amp; metrics** | `GET /api/v1/health`, `GET /api/v1/health/ready`, `GET /metrics` (Prometheus), `GET /api/v1/openapi.json` |
| **Auth &amp; sessions** | `POST /api/v1/auth/register`, `POST /login`, `POST /refresh`, `POST /logout`, `GET /me` |
| **Workspaces &amp; RBAC** | `/api/v1/workspaces`, `/{id}/members`, `/{id}/folders`, `/{id}/collections` |
| **Providers &amp; models** | `/api/v1/workspaces/{id}/providers`, `/{provider_id}/models` |
| **Documents &amp; RAG** | `POST /workspaces/{id}/documents`, `GET /documents/{doc_id}/chunks`, `POST /rag/query` |
| **Agents &amp; memory** | `/workspaces/{id}/agents`, `/{agent_id}/tools/execute`, `/workspaces/{id}/memories` |
| **Chat SSE &amp; Admin** | `POST /runs/stream`, `POST /runs/{run_id}/cancel`, `/admin/quota`, `/admin/usage`, `/admin/audit-logs` |

</details>

<details>
<summary><strong>Engineering Docs, ADRs &amp; Governance</strong></summary>

<br />

- **ADRs (`docs/adr/`):** `ADR-001` (Modular monolith + ARQ) · `ADR-002` (`pgvector` + RRF) · `ADR-003` (`HttpOnly` + CSRF) · `ADR-004` (`pypdf`/`python-docx`) · `ADR-005` (Pub/Sub cancellation) · `ADR-006` (Valkey 8 BSD-3-Clause)
- **Specs &amp; validation (ES):** [Technical dossier](./docs/es/compuerta-1-expediente-tecnico.md) · [Technical design](./docs/es/compuerta-2-diseno-tecnico.md) · [Validation report](./docs/es/compuerta-3-validacion-tecnica.md) · [Pilot report](./docs/validation/compuerta-3.5-piloto-tecnico.md)
- **Operations &amp; security:** [Operations runbook](./docs/es/operacion-runbook.md) · [SECURITY.md](./SECURITY.md) · [CONTRIBUTING.md](./CONTRIBUTING.md) · [NOTICE](./NOTICE) · [CHANGELOG.md](./CHANGELOG.md)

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
<summary><strong>Repository Structure</strong></summary>

<br />

```text
aether/
├── backend/              # Modular FastAPI API (9 domains), ARQ worker, Alembic & pytest
├── frontend/             # React 19 + TypeScript strict + Tailwind v4 + Vitest
├── docs/
│   ├── adr/              # Architecture Decision Records (ADR-001..006)
│   ├── es/               # Technical specs & operations runbook
│   ├── validation/       # Technical pilot evidence
│   ├── screenshots/      # 10 Retina 2× screenshots (2880×1800)
│   ├── social-preview.*  # GitHub OpenGraph 1280×640 social preview card
│   └── *.svg             # 16 adaptive light/dark vector graphics
├── .github/              # CI/CD (ruff, mypy, pytest, tsc, vitest, Trivy, SBOM) & Dependabot
├── docker-compose.yml    # Reproducible local stack with segmented networks
└── SECURITY.md / NOTICE / LICENSE / CHANGELOG.md
```

</details>

---

## Architectural Design Trade-offs

| Decision | Why It Was Chosen | Accepted Trade-off & Mitigation |
| :--- | :--- | :--- |
| **Modular FastAPI monolith + ARQ worker** ([`ADR-001`](docs/adr/ADR-001-monolito-modular-arq.md)) | Simple deployment and low latency across domains without RPC overhead. | API scales as a single unit; mitigated by offloading ingestion and embeddings to ARQ. |
| **PostgreSQL 16 + `pgvector` HNSW + RRF (`k=60`)** ([`ADR-002`](docs/adr/ADR-002-postgres-pgvector-rrf.md)) | ACID consistency and workspace isolation in a single relational/vector engine. | Lower ceiling than a dedicated vector cluster; ideal for hundreds of thousands of chunks per tenant. |
| **Valkey 8 (BSD-3-Clause) Pub/Sub for SSE cancel** ([`ADR-005`](docs/adr/ADR-005-cancelacion-pubsub.md), [`ADR-006`](docs/adr/ADR-006-valkey-licencia-bsd.md)) | Permissive license and **`15.4 ms`** cooperative stream cancellation. | Pub/Sub is fire-and-forget across restarts; mitigated by persisting `status=cancelled` in PostgreSQL. |
| **`default-deny` agents + `<retrieved_context untrusted="true">`** ([`ADR-003`](docs/adr/ADR-003-sesiones-httponly-csrf.md)) | Defense-in-depth against prompt injection and post-DNS SSRF. | Requires explicitly granting each tool; prioritizes safety over unrestricted automation. |

---

## Evidence and Benchmarks

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/benchmarks-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/benchmarks-light.svg" />
    <img alt="Aether verified latency headroom and SLO telemetry" src="docs/benchmarks-dark.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/tests-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/tests-light.svg" />
    <img alt="Visual summary of verified execution evidence in Aether" src="docs/tests-dark.svg" width="100%" />
  </picture>
</p>

| Suite / Verification | Status | Verified Evidence |
| :--- | :---: | :--- |
| **Cooperative cancel (Ollama + Valkey)** | `PASSED` | `nomic-embed-text` (`768` dim, `646.3 ms`); cancel **`15.4 ms`** (SLO `< 500 ms`). |
| **Hostile ingestion + `pgvector` HNSW** | `PASSED` | Corrupt PDF rejected, DOCX *zip-bomb* (`505` entries) blocked, isolated RRF. |
| **Live Docker Compose + Alembic** | `PASSED` | Migrated on **PostgreSQL 16 + `pgvector`** (`0003_agents_chat_memory_admin (head)`). |
| **Live E2E + restart persistence** | `PASSED` | `12/12` checks green; `2/2` messages preserved after `docker restart aether-api`. |
| **Live performance (`/api/v1/workspaces`)** | `PASSED` | `avg = 4.4 ms`, **`p95 = 5.6 ms`** (SLO `< 250 ms`). |
| **Backend (`pytest`, `ruff`, `mypy --strict`)** | `PASSED` | **`22/22` tests**, `All checks passed!`, `65` source files clean. |
| **Frontend (`tsc`, `vitest`, `vite build`)** | `PASSED` | `0` TypeScript errors, **`2/2` Vitest tests**, production bundle built. |
| **Retina visual captures (`1440×900 @2x`)** | `PASSED` | **`10` PNGs (`2880×1800`)** + **`social-preview.png` (`1280×640`)**. |

---

## Real-World Usage Scenarios

<details open>
<summary><strong>Scenario 1 — 100% offline Hybrid RAG with Ollama & verifiable citations</strong></summary>

```bash
curl -N -X POST http://localhost:8000/api/v1/chat/stream \
  -H "Content-Type: application/json" \
  -b cookies.txt -H "X-CSRF-Token: $CSRF" \
  -d '{"workspace_id":"ws_personal","model":"qwen2.5:7b-instruct","use_rag":true,"message":"How does Aether protect sessions?"}'
```

```text
event: context    -> {"chunks": 2, "fusion": "rrf_k60", "wrapper": "<retrieved_context untrusted=\"true\">"}
event: citations  -> {"sources": [{"file": "arquitectura-seguridad.pdf", "page": 3, "rrf_score": 0.0328}]}
```

</details>

<details>
<summary><strong>Scenario 2 — Cooperative SSE cancellation (<code>15.4 ms</code> via Valkey 8 Pub/Sub)</strong></summary>

```text
POST /api/v1/runs/$RUN_ID/cancel  ->  202 Accepted
{"signal": "valkey_pubsub", "latency_ms": 15.4, "db_status": "cancelled"}
```

</details>

<details>
<summary><strong>Scenario 3 — Hostile DOCX zip-bomb rejected (<code>422 RFC 9457</code>)</strong></summary>

```json
{"type":"https://aether.local/errors/unsafe-archive","title":"Archive limit exceeded","status":422,"detail":"DOCX archive rejected: 505 entries exceed safe ingestion limit."}
```

</details>

<details>
<summary><strong>Scenario 4 — <code>default-deny</code> agent blocking unauthorized tool (<code>403</code>)</strong></summary>

```json
{"type":"https://aether.local/errors/tool-denied","title":"Tool execution denied by policy","status":403,"detail":"Agent policy is default-deny; tool 'http_fetch' is not granted for this role."}
```

</details>

---

## Quick Start

```bash
# 1. Environment variables & full stack
cp .env.example .env
docker compose up -d --build

# 2. Alembic migrations (PostgreSQL 16 + pgvector)
docker exec aether-api alembic upgrade head

# 3. Optional local Ollama (Apache-2.0)
docker compose --profile local-ai up -d ollama
```

---

## Roadmap

| Version | Status | Key Milestones |
| :--- | :---: | :--- |
| **`v0.1.0`** | Completed | 9 functional modules, Docker Compose, adaptive SVGs, and E2E foundation. |
| **`v0.2.0`** | Current | Real orchestrator with `CircuitBreaker`, Prometheus `/metrics`, Markdown + inline `[1]` citations, **Run Trace Inspector**, polished `v0.2.0` UI, flagship SVGs & `social-preview.png`. |
| **`v1.0.0`** | Next | Native `pgvector` embeddings in ARQ worker, automated RAG evaluation & Terraform cloud reference deployment. |

## License

Licensed under **MIT**. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [SECURITY.md](SECURITY.md).

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/footer-light.svg" />
    <img alt="Aether — Modular AI Observatory by Design" src="docs/footer-dark.svg" width="100%" />
  </picture>
  <br />
  <a href="#top"><sub>↑ Back to top</sub></a>
</div>
