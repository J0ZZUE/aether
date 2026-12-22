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

## Verification Evidence (`v0.1.0`)

| Suite / Control | Status | Result |
| :--- | :---: | :--- |
| Technical Pilot **Gate 3.5** (`P1` Ollama + `P2` Docs/`pgvector`) | **`PASSED`** | `cancel_latency = 15.4 ms`, `zip-bomb` blocked, isolated `HNSW + RRF` |
| Backend `pytest` | **`PASSED`** | `21 passed` (auth, CSRF, isolation, SSRF, `zip-bomb`, agents, SSE, quotas) |
| Backend `ruff` & `mypy --strict` | **`PASSED`** | `All checks passed!`, `no issues found in 63 source files` |
| Frontend `tsc --noEmit` & `vite build` | **`PASSED`** | Zero type errors; production bundle built |
| Frontend `vitest run` | **`PASSED`** | `2 passed` (Login/Register, dark theme, and all 8 operational states) |
| `docker compose config` | **`PASSED`** | Validated segmented network topology |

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
