<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/aether-banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./docs/aether-banner-light.svg">
  <img alt="Aether — Modular AI Ecosystem" src="./docs/aether-banner-light.svg" width="100%">
</picture>

> [Español](./README.md) | English (mirror)

Modular AI platform engineered for **real-world usage**: local models (**Ollama**) and external providers (**OpenAI-compatible**, **Anthropic**, **Google Gemini**), permissioned agents, secure document ingestion (**PDF, MD, TXT, DOCX**), **hybrid RAG with verifiable citations**, configurable memory, and isolated workspaces.

## 9 Implemented Modules (`v0.1.0`)

| Module | Key Capabilities |
| :--- | :--- |
| **1. Identity** | Argon2id, short-lived JWT (`15 min`), rotating `HttpOnly` refresh token, **CSRF double-submit**, and audit logging. |
| **2. Conversations** | Persistent chats, **SSE streaming** (`token`, `citation`, `usage`, `done`, `cancelled`), and cooperative cancel. |
| **3. Models & Providers** | Adapters for **Ollama**, **OpenAI-compatible**, **Anthropic**, and **Google Gemini**; **AES-256-GCM** & **SSRF** blocking. |
| **4. Agents** | Versioned prompts (`prompt_version`) and 6 safe tools (AST `calculator`) under ***default-deny*** policy. |
| **5. Documents** | MIME/magic-bytes validation, `25 MB` limit, anti-*zip-bomb* (`500` entries / `50 MB`) for PDF, MD, TXT, and DOCX. |
| **6. Hybrid RAG** | Vector + lexical search via **RRF (`k=60`)**, strict `workspace_id` isolation, and verifiable citations. |
| **7. Memory** | Configurable persistent user memory with inspection and permanent deletion. |
| **8. Workspaces** | Projects, folders, collections, and RBAC matrix (`workspace_admin`, `member`, `viewer`). |
| **9. Administration** | FinOps quotas (`429` RFC 9457), usage summary, and UTC `audit_logs`. |

## Real Screenshots (Retina 2× · `2880×1800`)

### Auth & Onboarding (Light / Dark)
| Light Mode | Dark Mode |
| :---: | :---: |
| ![Aether Login Light](./docs/screenshots/01-auth-light.png) | ![Aether Login Dark](./docs/screenshots/02-auth-dark.png) |

### Module Gallery (2×3)
| Chat RAG (Dark) | Chat RAG (Light) | Documents (Light) |
| :---: | :---: | :---: |
| ![Chat RAG Dark](./docs/screenshots/03-chat-rag-dark.png) | ![Chat RAG Light](./docs/screenshots/04-chat-rag-light.png) | ![Documents](./docs/screenshots/05-documents-light.png) |
| **Agents (Dark)** | **Providers (Light)** | **Administration (Dark)** |
| ![Agents](./docs/screenshots/06-agents-dark.png) | ![Providers](./docs/screenshots/07-providers-light.png) | ![Administration](./docs/screenshots/08-admin-dark.png) |

## Verification Evidence (`v0.1.0`)

| Suite / Control | Status | Result |
| :--- | :---: | :--- |
| Live Docker Compose + Alembic (`PostgreSQL 16 + pgvector`) | **`PASSED`** | `0003_agents_chat_memory_admin (head)` |
| Live E2E + persistence after `docker restart aether-api` | **`PASSED`** | `2/2` messages preserved, **p95 = `5.6 ms`** (SLO `< 250 ms`) |
| Live Security (`SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `SEC-07`) | **`PASSED`** | CSRF `403`, SSRF `422`, `zip-bomb` `422`, tool denied `403`, encrypted keys |
| Playwright visual E2E (`1440×900 @2x`) | **`PASSED`** | `8` lossless PNG screenshots (`2880×1800`) |
| Technical Pilot **Gate 3.5** (`P1` Ollama + `P2` Docs/`pgvector`) | **`PASSED`** | `cancel_latency = 15.4 ms`, `zip-bomb` blocked, isolated `HNSW + RRF` |
| Backend `pytest`, `ruff` & `mypy --strict` | **`PASSED`** | `21 passed`, `All checks passed!`, `63 source files` clean |
| Frontend `tsc --noEmit`, `vitest run` & `vite build` | **`PASSED`** | Zero type errors; `2 passed`; production bundle built |

## Quick Start (local)

```bash
cp .env.example .env
docker compose up -d postgres valkey minio api worker web
```

To enable local **Ollama** (optional profile):

```bash
docker compose --profile local-ai up -d ollama
```

## License & Attribution

Code is licensed under [MIT](./LICENSE). See [NOTICE](./NOTICE) for granular third-party licensing (engine/SDK vs. Apache-2.0 model weights, Valkey BSD-3-Clause, dev-only MinIO AGPLv3, and fonts).
