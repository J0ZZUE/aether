# Aether — Paquete de Diseño Técnico (Compuerta 2)

| Metadato | Valor |
| :--- | :--- |
| **Proyecto** | `Aether` — Ecosistema modular de inteligencia artificial |
| **Documento** | Compuerta 2 — Paquete de diseño técnico previo al desarrollo |
| **Versión** | `1.1` |
| **Fecha** | `2026-12-22` |
| **Clasificación** | **Tier 1** — *Alta criticidad / Operación completa* |
| **Dependencia** | [Compuerta 1 — Expediente técnico integral (v1.1)](./compuerta-1-expediente-tecnico.md) |
| **Estado** | **Aprobada** (auditada y refinada antes de Compuerta 3) |

---

## Resumen ejecutivo

Este paquete cierra las **decisiones técnicas concretas** que dejó abiertas la Compuerta 1: stack y librerías exactas, mecanismo de sesión/CSRF, cifrado de API keys, permisos de integraciones, diseño interno del orquestador/RAG/agentes/ingesta, contratos SSE y de errores (RFC 9457), cuotas FinOps, topología de infraestructura local y cloud, pipeline CI/CD y ADRs iniciales.

> [!IMPORTANT]
> **Sin duplicación:** Los requisitos funcionales, *Non-Goals*, matriz de roles y criterios de aceptación viven en la Compuerta 1. Este documento define **cómo** se construye cada pieza sin ambigüedad antes de validar compatibilidad/licencias en la **Compuerta 3**.

---

## 1. Stack aprobado y herramientas seleccionadas

| Capa | Selección concreta | Rol / Notas clave |
| :--- | :--- | :--- |
| **Backend** | Python `3.12+`, FastAPI, Pydantic v2, SQLAlchemy 2.0 async (`asyncpg`), Alembic, `pgvector`, `httpx` | Monolito modular async; gestión de dependencias con `uv` (`uv.lock`). |
| **Calidad Backend** | `ruff` (lint + formato), `mypy --strict`, `pytest` + `pytest-asyncio` | Ejecutados en *pre-commit* y CI. |
| **Cola y Workers** | **ARQ** sobre Redis `7` | Procesamiento asíncrono liviano, nativo `asyncio`, con reintentos exponenciales y DLQ explícita. |
| **Extracción Docs** | **`pypdf`** (BSD-3-Clause), **`python-docx`** (MIT), Markdown/TXT nativo | Evita licencias copyleft fuertes como PyMuPDF (AGPLv3). |
| **Frontend** | React `19`, TypeScript (`strict: true`), Vite, Tailwind CSS v4 | Tokens semánticos propios para modo claro/oscuro; sin plantillas genéricas. |
| **Estado y UI** | TanStack Query, Zustand, React Router, Radix UI | Primitivas accesibles para cumplir **WCAG 2.1 AA**. |
| **Calidad Frontend** | ESLint, `tsc --noEmit`, Vitest, Testing Library, Playwright, `@axe-core/playwright` | Pruebas unitarias, E2E y auditoría de accesibilidad automatizada. |
| **Datos y Storage** | PostgreSQL `16` + `pgvector`, Redis `7`, MinIO (local) / S3 (cloud) | Persistencia transaccional, vectores HNSW, colas y objetos desacoplados. |
| **Observabilidad** | OpenTelemetry + Prometheus + Grafana | Trazas distribuidas, métricas p95/TTFT y logs JSON estructurados sin secretos. |

---

## 2. Identidad, sesiones, cifrado y permisos de integraciones

### 2.1 Sesiones, contraseñas y CSRF
- **Hashing de contraseñas:** **Argon2id** (parámetros recomendados OWASP).
- **Access Token:** JWT firmado (`HS256`/`EdDSA`), expiración corta de **15 minutos**, enviado en cookie `HttpOnly; Secure; SameSite=Lax`.
- **Refresh Token:** token opaco rotatorio de **7 días**, almacenado como hash **SHA-256** en la tabla `sessions` (permite revocación inmediata por dispositivo o global).
- **CSRF:** **`APLICABLE`** (debido al uso de cookies `HttpOnly`). Se implementa patrón *double-submit token* validado en toda operación mutante (`POST`/`PUT`/`PATCH`/`DELETE`), además de `SameSite=Lax` y verificación de cabecera `Origin`.

### 2.2 Cifrado de API keys en reposo
- Las credenciales de proveedores (`model_providers.api_key_encrypted`) se cifran con **AES-256-GCM** usando *Envelope Encryption*:
  - Cada registro guarda `key_id`, `nonce` y `ciphertext`.
  - La clave maestra proviene exclusivamente de variable de entorno / *Secret Manager* (`AETHER_ENCRYPTION_KEYS`), soportando rotación sin caída del servicio.
  - La API **nunca devuelve** la clave descifrada; solo expone estado y últimos 4 caracteres (`sk-...abcd`).

### 2.3 Matriz de permisos y fronteras de red de integraciones

| Integración | Endpoints / Acciones permitidas | Controles de seguridad y red |
| :--- | :--- | :--- |
| **Ollama (local)** | `/api/chat`, `/api/embed`, `/api/tags` | Solo red interna Docker (`backend_net`). Sin exposición al host en producción. |
| **OpenAI-compatible** | `/v1/chat/completions`, `/v1/embeddings`, `/v1/models` | **Bloqueo SSRF post-DNS** en `base_url`: resuelve DNS y rechaza IPs privadas, *loopback*, *link-local* y metadata cloud (`169.254.169.254`) contra *DNS rebinding*. Permite lista blanca explícita de `super_admin` vía `AETHER_ALLOWED_INTERNAL_HOSTS`. |
| **Anthropic** | `/v1/messages` | TLS obligatorio, *timeout* explícito, cabecera `x-api-key` solo en memoria de ejecución. |
| **Google Gemini** | `streamGenerateContent`, `embedContent` | TLS obligatorio, validación de dominio oficial (`generativelanguage.googleapis.com`). |
| **MinIO / S3** | `PutObject`, `GetObject`, `DeleteObject` | Credenciales de mínimo privilegio acotadas exclusivamente al bucket `aether-documents`. |

---

## 3. Diseño definitivo del motor

### 3.1 Flujo de chat RAG, herramientas y cancelación cooperativa

```mermaid
sequenceDiagram
    participant U as Usuario (React UI)
    participant A as FastAPI API
    participant R as Redis (Cancel/State)
    participant O as AI Orchestrator
    participant G as RAG (pgvector)
    participant M as Model Adapter

    U->>A: POST /api/v1/runs/stream
    A->>O: Crea run_id + valida cuota y RBAC
    O->>R: SUBSCRIBE cancel:{run_id} (una vez por turno)
    O->>G: Consulta híbrida (RRF) por workspace_id
    G-->>O: Top-K chunks + metadata
    O->>M: stream_chat (contexto marcado untrusted)
    loop Streaming SSE
        M-->>O: token / tool_call
        O->>O: Verifica asyncio.Event local en memoria
        O-->>U: event: token / tool_call / citation
    end
    opt Usuario cancela
        U->>A: POST /api/v1/runs/{run_id}/cancel
        A->>R: PUBLISH cancel:{run_id} "stop"
        R-->>O: Dispara asyncio.Event local
        O-->>U: event: cancelled (libera conexión LLM)
    end
    O-->>U: event: usage + done
```

### 3.2 `BaseModelAdapter`, *circuit breaker* y *fallback*
- Interfaz común `BaseModelAdapter`:
  - `stream_chat(messages, tools, config, cancel_event) -> AsyncIterator[AdapterEvent]`
  - `embed(texts, model) -> list[list[float]]`
  - `health_check() -> ProviderHealth`
  - `list_models() -> list[ModelInfo]`
- **Circuit Breaker por proveedor:** estados `closed`, `open` (tras 5 fallos consecutivos, pausa de 30 s) y `half_open` (1 petición de prueba).
- **Fallback controlado:** si un proveedor externo entra en `open` o excede *timeout*, y el espacio tiene `fallback_to_local = true`, el orquestador enruta al modelo Ollama configurado y notifica al usuario en la UI (*estado degradado*).

### 3.3 Bucle de agentes y defensa contra *prompt injection*
- **Límite de ejecución:** `max_iterations = 5` llamadas a herramientas por `run_id` y *timeout* total por turno (`90 s`).
- **Autorización *default-deny*:** antes de ejecutar cada herramienta se valida `(user_role, workspace_id, agent_id, tool_name)` y los parámetros contra su esquema Pydantic/JSON Schema. Tanto ejecuciones permitidas como denegadas se registran en `audit_logs`.
- **Aislamiento de contexto no confiable:** todo fragmento recuperado se inyecta envuelto en `<retrieved_context untrusted="true" chunk_id="...">...</retrieved_context>`, acompañado de instrucción de sistema que prohíbe obedecer órdenes embebidas en documentos.
- **Verificación de citas:** toda referencia emitida en el evento `citation` debe existir en el conjunto de `chunk_ids` realmente recuperados durante ese `run_id`; las citas inventadas se descartan antes de llegar al usuario.

### 3.4 RAG híbrido y consistencia vectorial
- **Búsqueda híbrida:** combina similitud coseno en `pgvector` (índice **HNSW**) con búsqueda léxica `tsvector` de PostgreSQL mediante **Reciprocal Rank Fusion (RRF, k = 60)**.
- **Consistencia de embeddings:** cada colección guarda `embedding_model` y `embedding_dim`. Si cambia el modelo de embeddings, se exige re-indexación explícita en lugar de mezclar vectores incompatibles.

### 3.5 Pipeline seguro de documentos (fallo no destructivo)
- **Límites estrictos:** tamaño máximo de archivo **`25 MB`**, tamaño descomprimido máximo en DOCX **`50 MB`** y máximo **`500` entradas ZIP** (protección anti-*zip-bomb*).
- **Validación:** verificación de extensión permitida, MIME y *magic bytes* antes de subir a MinIO/S3.
- **Chunking:** bloques de ~`800` tokens con *overlap* de `120` tokens, preservando número de página, encabezado/sección y posición.
- **Re-indexación no destructiva:** los nuevos chunks se escriben con `version = current + 1`; solo al completarse sin errores se actualiza atómicamente `active_version`. Si falla, la versión anterior sigue activa y el documento reporta estado *fallo no destructivo* o *parcial*.

---

## 4. Contratos API, errores y cuotas FinOps

### 4.1 Formato estándar de errores (RFC 9457)
Toda respuesta de error HTTP (`4xx`/`5xx`) devuelve `application/problem+json`:
```json
{
  "type": "https://aether.local/errors/quota-exceeded",
  "title": "Límite de tokens alcanzado",
  "status": 429,
  "detail": "El espacio alcanzó su cuota mensual configurada.",
  "instance": "/api/v1/runs/stream",
  "request_id": "req_01J..."
}
```

### 4.2 Eventos SSE de `/api/v1/runs/stream`
| Evento | Payload mínimo | Propósito |
| :--- | :--- | :--- |
| `token` | `{"run_id": "...", "delta": "..."}` | Fragmento incremental de respuesta. |
| `tool_call` | `{"call_id": "...", "tool": "...", "args": {...}}` | Inicio de invocación autorizada. |
| `tool_result` | `{"call_id": "...", "status": "ok\|denied\|error", "summary": "..."}` | Resultado resumido de herramienta. |
| `citation` | `{"chunk_id": "...", "document_id": "...", "page": 3, "excerpt": "..."}` | Referencia verificada del `run_id`. |
| `usage` | `{"tokens_in": 420, "tokens_out": 180, "cost_usd": 0.0021, "latency_ms": 940}` | Trazabilidad y consumo. |
| `cancelled` | `{"run_id": "...", "reason": "user_requested"}` | Confirmación de corte limpio. |
| `error` | `{"code": "provider_timeout", "message": "...", "recoverable": true}` | Error controlado sin perder historial. |
| `done` | `{"run_id": "...", "message_id": "..."}` | Cierre del stream. |

### 4.3 Cuotas FinOps
Cada espacio define `max_tokens_daily`, `max_tokens_monthly` y `max_cost_usd_monthly`. Al llegar al **80%** se emite advertencia en UI/logs; al **100%** se aplica corte preventivo (`429`) salvo que exista *fallback* local a Ollama permitido por política.

### 4.4 Idempotencia y Rate Limiting
- **Idempotencia:** `POST /api/v1/runs/stream` y `POST /api/v1/documents` aceptan cabecera `Idempotency-Key` (TTL `24 h` en Redis) para evitar ejecuciones o ingestas duplicadas ante reintentos de red.
- **Límites por tier de endpoint:**
  - `/api/v1/auth/*`: `10 req/min` por IP.
  - `/api/v1/runs/stream`: `30 req/min` por usuario.
  - `/api/v1/documents` (carga): `20 archivos / 10 min` por espacio.
  - CRUD general: `120 req/min` por usuario.

---

## 5. Estrategia de infraestructura, observabilidad y CI/CD

### 5.1 Entorno local productivo (`docker-compose.yml`)
- **Redes aisladas:** `frontend_net` (Frontend ↔ API) y `backend_net` (API ↔ Worker ↔ PostgreSQL ↔ Redis ↔ MinIO ↔ Ollama).
- **Servicios:** `frontend` (nginx *non-root*), `api` (FastAPI *non-root*), `worker` (ARQ *non-root*), `postgres` (`pgvector/pgvector:pg16`), `redis` (`redis:7-alpine`), `minio`, y perfiles opcionales `cpu`/`gpu` para `ollama` y `observability` para Prometheus/Grafana/OTel Collector.
- **Hardening:** imágenes con versión fija, *health checks* obligatorios, límites `mem_limit`/`cpus` y volúmenes persistentes para datos de BD y objetos.

### 5.2 Arquitectura Cloud de Referencia
- **Red y cómputo:** VPC con subredes públicas (ALB + TLS) y privadas (API + Workers en contenedores escalables).
- **Datos gestionados:** RDS PostgreSQL + `pgvector` (Multi-AZ), ElastiCache Redis, S3 con cifrado KMS y versionado, Secrets Manager para `AETHER_ENCRYPTION_KEYS`.
- **Escenarios FinOps:** modo *solo local/bajo costo* (instancia única Docker) vs. modo *producción Tier 1* (Multi-AZ con autoescalado de workers).

### 5.3 Pipeline CI/CD (GitHub Actions)
1. **Lint y tipos:** `ruff`, `mypy --strict`, ESLint, `tsc --noEmit`.
2. **Pruebas:** `pytest` (unitarias + integración con servicios), `vitest` y `playwright` (incluyendo `@axe-core/playwright`).
3. **Seguridad y cadena de suministro:** Semgrep, Trivy (filesystem e imágenes Docker), verificación de *lockfiles* (`uv.lock` y `package-lock.json`) y generación de **SBOM CycloneDX**.
4. **RPO/RTO:** script documentado de backup y restauración `pg_dump`/`pg_restore` probado antes del release.

---

## 6. ADRs iniciales y transición a Compuerta 3

### ADRs a registrar en `docs/adr/`
- **ADR-001:** Monolito modular en FastAPI + ARQ en vez de microservicios.
- **ADR-002:** PostgreSQL + `pgvector` con búsqueda híbrida RRF como almacén único.
- **ADR-003:** Sesiones JWT corto + Refresh opaco en cookie `HttpOnly` + CSRF.
- **ADR-004:** `pypdf` (BSD-3-Clause) y `python-docx` (MIT) evitando copyleft fuerte (AGPLv3).
- **ADR-005:** Cancelación cooperativa de streaming vía Redis + `asyncio.Event`.

### Siguiente paso — Compuerta 3 (Validación técnica)
Esta Compuerta 2 deja todo listo para la **Compuerta 3**, donde se auditará la matriz de compatibilidad y licencias (motor/SDK vs. pesos de modelos de IA y datasets), estado de mantenimiento *upstream*, SBOM inicial y confirmación de los elementos **`requiere prueba práctica`** para el piloto de **Compuerta 3.5** (Ollama + cancelación real; documentos hostiles + `pgvector`).

> [!NOTE]
> **Estado de cierre:** Compuerta 2 auditada, refinada (v1.1) y **aprobada**. La validación de licencias, compatibilidad, seguridad y alcance del piloto se documenta en la **Compuerta 3 — Paquete de validación técnica** (`docs/es/compuerta-3-validacion-tecnica.md`).
