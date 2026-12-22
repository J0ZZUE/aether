<a id="top"></a>
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/banner-light.svg" />
    <img alt="Aether — Modular AI Ecosystem" src="docs/banner-dark.svg" width="100%" />
  </picture>

  <br />

  <p>
    <a href="README.md">Español</a> · <strong>English</strong>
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
    <a href="#purpose-and-vision"><strong>Purpose</strong></a> ·
    <a href="#visual-tour"><strong>Visual Tour</strong></a> ·
    <a href="#real-test-evidence"><strong>Test Evidence</strong></a> ·
    <a href="#modules-and-capabilities"><strong>Modules</strong></a> ·
    <a href="#architecture"><strong>Architecture</strong></a> ·
    <a href="#local-development"><strong>Local Dev</strong></a>
  </p>

  <p align="center">
    <sub>
      <strong>Aether</strong> unifies local models (<strong>Ollama</strong>) and external providers (<strong>OpenAI-compatible</strong>, <strong>Anthropic</strong>, <strong>Google Gemini</strong>), <strong><em>default-deny</em></strong> permissioned agents, secure document ingestion, and <strong>hybrid RAG with verifiable citations</strong> — inside isolated workspaces with reproducible local operation.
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
    <img alt="Aether key pillars" src="docs/bento-dark.svg" width="100%" />
  </picture>
</p>

<br />
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/divider-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/divider-light.svg" />
  <img alt="" src="docs/divider-dark.svg" width="100%" />
</picture>

## Purpose and Vision

Running AI in production often fragments across disconnected UIs, leaked API keys, untraceable answers, and over-privileged agents. **Aether** brings the full lifecycle together in a **secure-by-design, auditable, real-world-ready** platform built around four decisions:

1. **Multi-provider without lock-in:** run **100% locally with Ollama** (`qwen2.5` & `nomic-embed-text`, **Apache-2.0**) or plug in OpenAI-compatible, Anthropic, and Google Gemini via a unified `BaseModelAdapter` with circuit breakers.
2. **Verifiable hybrid RAG:** store relational records and vectors in one ACID engine (**PostgreSQL 16 + `pgvector` HNSW**), fusing cosine similarity and lexical ranking with **Reciprocal Rank Fusion (RRF, `k=60`)**.
3. **Active OWASP LLM Top 10 defenses:** RAG chunks wrapped in `<retrieved_context untrusted="true">`, *default-deny* tool policies per agent and role, safe AST `calculator` (no `eval()`), and anti-*zip-bomb* DOCX checks.
4. **Editorial UI & accessibility:** crafted light/dark semantic tokens (WCAG 2.1 AA), selective *Liquid Glass*, and all **8 mandatory operational states**.

> [!TIP]
> **Security by design:** API keys are never returned decrypted (`KeyVault` **AES-256-GCM** with `key_id` rotation and masked previews `sk-...abcd`). Outbound provider URLs enforce **post-DNS SSRF blocking** against private ranges, loopback, and cloud metadata (`169.254.169.254`).

---

## Visual Tour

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

Real **Retina `2×` (`2880×1800`)** screenshots captured with **Playwright (Chromium)** against the live **Docker Compose** stack (`nginx` → `FastAPI` → `PostgreSQL 16` + `Valkey 8`):

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/05-documents-light.png" alt="Aether Documents and RAG Collections with expanded chunks" width="100%" />
      <br />
      <sub><strong>Documents &amp; Collections</strong> — Drag-and-drop ingestion, format badges, and live indexed <code>chunk</code> inspection.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/06-agents-dark.png" alt="Aether Agents with live default-deny tool runner" width="100%" />
      <br />
      <sub><strong>Agents &amp; Permissions</strong> — Live tool runner proving real <code>403 Default-Deny</code> enforcement.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/07-providers-light.png" alt="Aether multi-provider configuration with masked keys" width="100%" />
      <br />
      <sub><strong>Models &amp; Providers</strong> — Local Ollama, OpenAI-compatible, Anthropic &amp; Gemini; encrypted keys (<code>sk-...abcd</code>).</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/08-memory-dark.png" alt="Aether persistent memory with live search" width="100%" />
      <br />
      <sub><strong>Persistent Memory</strong> — Live search filter, <code>scope</code> badges, localized dates, and permanent deletion.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/09-admin-dark.png" alt="Aether Administration, FinOps quota bar and audit logs" width="100%" />
      <br />
      <sub><strong>Administration &amp; Audit</strong> — FinOps quota bar, <code>tabular-nums</code> KPIs, and event-type filters.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/04-chat-rag-light.png" alt="Aether Chat RAG in light mode with verifiable citations" width="100%" />
      <br />
      <sub><strong>Chat RAG (Light Mode)</strong> — WCAG 2.1 AA calibrated theme with verifiable citations and prompt starters.</sub>
    </td>
  </tr>
</table>

---

## Real Test Evidence

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/tests-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/tests-light.svg" />
    <img alt="Visual summary of verified test suites in Aether" src="docs/tests-dark.svg" width="100%" />
  </picture>
</p>

| Suite / Verification | Status | Verified Evidence |
| :--- | :---: | :--- |
| **Pilot 3.5 — P1 (Ollama + Valkey Pub/Sub)** | `PASSED` | `nomic-embed-text` (`768` dim, `646.3 ms`); cancel **`15.4 ms`** (SLO `< 500 ms`). |
| **Pilot 3.5 — P2 (Hostile docs + `pgvector`)** | `PASSED` | Corrupt PDF rejected, DOCX *zip-bomb* (`505` entries) blocked, isolated HNSW + RRF. |
| **Live Docker Compose + Alembic** | `PASSED` | Migrated on **PostgreSQL 16 + `pgvector`** (`0003_agents_chat_memory_admin (head)`). |
| **Live E2E + restart persistence** | `PASSED` | `12/12` checks green; `2/2` messages preserved after `docker restart aether-api`. |
| **Live performance (`/api/v1/workspaces`)** | `PASSED` | `avg = 4.4 ms`, **`p95 = 5.6 ms`** (SLO `< 250 ms`). |
| **Backend (`pytest`, `ruff`, `mypy --strict`)** | `PASSED` | **`22/22` tests**, `All checks passed!`, `65` source files clean. |
| **Frontend (`tsc`, `vitest`, `vite build`)** | `PASSED` | `0` TypeScript errors, **`2/2` Vitest tests**, production bundle built. |
| **Playwright visual E2E (`1440×900 @2x`)** | `PASSED` | **`10` lossless PNG screenshots (`2880×1800`)** including RAG citations, chunks, `403`, and `⌘K`. |

---

## Modules and Capabilities

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/modules-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/modules-light.svg" />
    <img alt="Aether 9 functional modules map" src="docs/modules-dark.svg" width="100%" />
  </picture>
</p>

1. **Identity:** Argon2id, short-lived JWT (`15 min`), rotating `HttpOnly` refresh token, and **CSRF double-submit**.
2. **Conversations:** persistent chats, **SSE streaming**, and cooperative cancellation.
3. **Models & Providers:** **Ollama**, **OpenAI-compatible**, **Anthropic**, and **Google Gemini** adapters with circuit breaker.
4. **Agents:** versioned prompts (`prompt_version`) and 6 safe tools under *default-deny* policy.
5. **Documents:** secure ingestion of **PDF, MD, TXT, DOCX** (`25 MB` max, magic bytes, anti-*zip-bomb* `500` entries / `50 MB`).
6. **Hybrid RAG:** `pgvector` HNSW + lexical ranking with **RRF (`k=60`)** and verifiable citations.
7. **Memory:** configurable persistent memory per user/workspace with permanent deletion.
8. **Workspaces:** projects, folders, collections, and strict `workspace_id` RBAC.
9. **Administration:** FinOps quotas (`429` RFC 9457), usage summary, and UTC `audit_logs`.

---

## Architecture

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/workflow-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/workflow-light.svg" />
    <img alt="Aether 4-stage execution workflow" src="docs/workflow-dark.svg" width="100%" />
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
    <img alt="Aether color tokens" src="docs/palette-dark.svg" width="100%" />
  </picture>
</p>

## Roadmap

| Version | Status | Key Milestones |
| :--- | :---: | :--- |
| **`v0.1.0`** | Completed | 9 functional modules, Gates 1–3.5, Docker Compose, 16 SVGs, and 10 Retina 2× screenshots. |
| **`v0.2.0`** | Completed | Real orchestrator with `CircuitBreaker`, Prometheus `/metrics`, Markdown + Copy, inline `[1]` citations, **Run Trace Inspector**, chat CRUD/MD export & OSS templates. |
| **`v1.0.0`** | Next | Native `pgvector` embeddings in ARQ worker, automated RAG evaluation, and Terraform cloud reference deployment. |

## Local Development

```bash
cp .env.example .env
docker compose up -d --build
docker exec aether-api alembic upgrade head
# Optional local Ollama (Apache-2.0):
docker compose --profile local-ai up -d ollama
```

## License

Licensed under **MIT**. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [SECURITY.md](SECURITY.md).

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/footer-light.svg" />
    <img alt="Aether — Modular AI Ecosystem by Design" src="docs/footer-dark.svg" width="100%" />
  </picture>
  <br />
  <a href="#top"><sub>↑ Back to top</sub></a>
</div>
