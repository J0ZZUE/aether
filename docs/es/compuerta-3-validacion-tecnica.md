# Aether — Paquete de Validación Técnica (Compuerta 3)

| Metadato | Valor |
| :--- | :--- |
| **Proyecto** | `Aether` — Ecosistema modular de inteligencia artificial |
| **Documento** | Compuerta 3 — Paquete de validación técnica previo al desarrollo |
| **Versión** | `1.1` |
| **Fecha** | `2026-12-22` |
| **Clasificación** | **Tier 1** — *Alta criticidad / Operación completa* |
| **Dependencia** | [Compuerta 2 — Paquete de diseño técnico (v1.1)](./compuerta-2-diseno-tecnico.md) |
| **Estado** | **Aprobada** (auditada y refinada antes de Compuerta 3.5) |

---

## Resumen ejecutivo

Esta **Compuerta 3** es la última revisión antes de escribir código de producto. Valida compatibilidad, mantenimiento *upstream* y **licencias granulares** (separando código/motor vs. servicios con restricciones SaaS, pesos de modelos de IA, tipografías y datasets), documenta restricciones reales de APIs de los cuatro proveedores, define la matriz obligatoria de pruebas de seguridad/aislamiento, verifica el entorno local disponible y separa explícitamente qué queda **validado documentalmente** frente a lo que **`requiere prueba práctica`** en el **Piloto técnico ejecutable (Compuerta 3.5)**.

> [!IMPORTANT]
> **Hallazgos clave de esta validación:**
> 1. **Licencia Redis → Valkey:** Redis `7.4+` incorporó licencias RSALv2/SSPLv1 con restricciones SaaS. Se aprueba **`Valkey 8` (BSD-3-Clause, 100% compatible con protocolo Redis)** o `redis:7.2-alpine` (BSD-3-Clause) para eliminar riesgo comercial.
> 2. **Anthropic sin embeddings:** Anthropic no provee endpoint nativo de embeddings; las colecciones RAG deberán usar **Ollama** (`nomic-embed-text`), **OpenAI-compatible** o **Google Gemini** para vectorización.

---

## 1. Matriz de compatibilidad, mantenimiento *upstream* y licencias granulares

*(Las versiones exactas de paquetes se fijarán en los lockfiles `uv.lock`/`requirements.lock` y `package-lock.json` al iniciar la implementación).*

### 1.1 Motor, SDKs y librerías (Backend y Frontend)

| Componente | Rango objetivo | Licencia | Mantenimiento *upstream* | Restricción comercial/SaaS |
| :--- | :--- | :--- | :--- | :--- |
| Python (Docker / Host) | `3.12` (Docker) / `3.13` (host) | PSF-2.0 | Activo | Ninguna |
| FastAPI | `0.115+` | MIT | Activo | Ninguna |
| Pydantic v2 | `2.x` | MIT | Activo | Ninguna |
| SQLAlchemy / Alembic | `2.0+` / `1.x` | MIT | Activo | Ninguna |
| `asyncpg` | `0.30+` | Apache-2.0 | Activo | Ninguna |
| `pgvector` (cliente) | `0.3+` | PostgreSQL License | Activo | Ninguna |
| ARQ | `0.26+` | MIT | Activo | Ninguna |
| `httpx` | `0.27+` | BSD-3-Clause | Activo | Ninguna |
| `pypdf` | `5.x` | BSD-3-Clause | Activo | Ninguna |
| `python-docx` | `1.1+` | MIT | Activo | Ninguna |
| `argon2-cffi` / `cryptography` | Estable | MIT / Apache-2.0+BSD | Activo | Ninguna |
| React / React Router | `19.x` / `7.x` | MIT | Activo | Ninguna |
| TypeScript | `5.x` | Apache-2.0 | Activo | Ninguna |
| Vite / Tailwind CSS | `6.x` / `4.x` | MIT | Activo | Ninguna |
| Radix UI / Lucide | Estable | MIT / ISC | Activo | Ninguna |

### 1.2 Servicios de infraestructura y restricciones SaaS

| Servicio | Selección validada | Licencia | Riesgo SaaS / Mitigación |
| :--- | :--- | :--- | :--- |
| **PostgreSQL + `pgvector`** | `pgvector/pgvector:pg16` | PostgreSQL License | Ninguno. Apto para uso comercial y SaaS. |
| **Cola / Caché / PubSub** | **`Valkey 8` (`valkey/valkey:8-alpine`)** o `redis:7.2-alpine` | **BSD-3-Clause** | Evita RSALv2/SSPLv1 de Redis `7.4+`. `Valkey 8` es 100% compatible vía protocolo RESP con `ARQ` y `redis-py` (**ADR-006**). |
| **Object Storage (local)** | **MinIO** (solo dev local) | AGPLv3 | Aislado a entorno local con atribución en `NOTICE`; en cloud se usa **AWS S3 / Cloudflare R2**. |
| **Observabilidad** | OpenTelemetry / Prometheus / Grafana | Apache-2.0 / Apache-2.0 / AGPLv3 | Grafana solo como herramienta interna de operación, nunca embebida en el producto. |

### 1.3 Separación: Motor IA vs. pesos de modelos, tipografías y datasets

| Activo | Selección por defecto | Licencia | Notas |
| :--- | :--- | :--- | :--- |
| **Motor local** | Ollama | MIT | Separado de los pesos descargados. |
| **Pesos LLM local** | `qwen2.5:3b` / `qwen2.5:7b` | **Apache-2.0** | Sin restricción SaaS/MAU. Otros modelos quedan bajo elección explícita del usuario. |
| **Pesos Embeddings local** | `nomic-embed-text` | **Apache-2.0** | 768 dimensiones, ligero para CPU local. |
| **Tipografías** | Inter / JetBrains Mono | SIL OFL 1.1 | Uso libre en web y empaquetado con atribución. |
| **Datasets benchmark** | Documentos propios / sintéticos | Propia / CC0 / MIT | Cero datasets no comerciales (NC). |

### 1.4 SBOM y atribución (`NOTICE`)
- En CI se generará automáticamente el **SBOM** en formato **CycloneDX** (Backend + Frontend + imágenes Docker).
- El archivo `NOTICE` del repositorio listará explícitamente las herramientas de terceros y la separación de licencias de motor/SDK vs. pesos de modelos e imágenes locales.

---

## 2. Restricciones reales de APIs de proveedores

| Proveedor | Streaming SSE | *Tool calling* | Embeddings | Errores / límites críticos a manejar |
| :--- | :--- | :--- | :--- | :--- |
| **Ollama (local)** | NDJSON por línea (`/api/chat`) | Depende del modelo | Sí (`/api/embed`) | RAM/CPU local, tiempo de carga inicial del modelo (*cold start*). |
| **OpenAI-compatible** | SSE `data: {...}` + `[DONE]` | Estándar `tool_calls` | Sí (`/v1/embeddings`) | Rate limits (`429`), *retry-after*, diferencias menores entre proveedores terceros (Groq/OpenRouter). |
| **Anthropic** | SSE tipado (`content_block_delta`) | Nativo (`tool_use`) | **No** (usar Ollama/OpenAI/Gemini) | Sobrecarga (`529`), cabecera `anthropic-version` obligatoria. |
| **Google Gemini** | `streamGenerateContent?alt=sse` | Nativo (`functionCall`) | Sí (`embedContent`) | Formato de roles/partes propio y cuotas por minuto en tier gratuito. |

---

## 3. Matriz de pruebas obligatorias de seguridad y aislamiento

| ID | Vector / Caso de prueba | Control validado | Criterio de paso |
| :--- | :--- | :--- | :--- |
| **SEC-01** | Lectura cross-workspace en API, RAG y Memoria | Filtrado obligatorio por `workspace_id` | `403`/`404` y cero fuga de fragmentos. |
| **SEC-02** | *Prompt injection* directo e indirecto en PDF/TXT | Etiquetado `<retrieved_context untrusted="true">` | El modelo no ejecuta instrucciones embebidas. |
| **SEC-03** | Invocación de herramienta no autorizada (`memory_write` por `viewer`) | Política *default-deny* en backend | Rechazada, no ejecutada y registrada en `audit_logs`. |
| **SEC-04** | SSRF / *DNS rebinding* en `base_url` OpenAI-compatible | Validación de IP resuelta post-DNS | Bloquea `127.0.0.1`, RFC1918 y `169.254.169.254`. |
| **SEC-05** | Petición mutante sin token CSRF o con `Origin` inválido | Patrón *double-submit* + `SameSite=Lax` | Rechazada con `403`. |
| **SEC-06** | PDF corrupto y DOCX *zip-bomb* simulado | Validación *magic bytes* + límites `25/50 MB` y `500` entradas | Rechazo limpio sin OOM ni caída del worker. |
| **SEC-07** | Fuga de API key en respuestas, trazas o logs | Cifrado **AES-256-GCM** + enmascaramiento | Solo se expone `sk-...abcd`, nunca el secreto. |

---

## 4. Entorno local verificado y escenarios de infraestructura

### 4.1 Estado real del entorno local (verificado)
| Herramienta | Estado | Nota operativa |
| :--- | :---: | :--- |
| `docker` | **Disponible (daemon apagado)** | `Docker Desktop` instalado; su *daemon* se detectó apagado antes del piloto. Encenderlo es requisito para ejecutar P1 y la parte `pgvector` de P2. |
| `python` | **Disponible** | `Python 3.13` en host (contenedores usarán `3.12-slim` para máxima compatibilidad de ruedas). |
| `node` / `npm` | **Disponible** | Listo para React 19 + Vite + Playwright. |
| `git` | **Disponible** | Control de versiones listo. |
| `uv` | No instalado | Opcional en host; se puede instalar o usar `venv` + `pip` con *lockfile* exportado. |
| `ollama` | No instalado en host | Se ejecutará vía contenedor Docker (`ollama` profile) sin ensuciar el host. |

### 4.2 Escenarios de región / infraestructura
- **Entorno Local Productivo (`USD 0`):** `docker compose up` con Ollama local (`qwen2.5:3b` + `nomic-embed-text`), `pgvector`, Valkey y MinIO.
- **Arquitectura Cloud de Referencia:** regiones `us-east-1` (AWS) o `us-central1` (GCP) por baja latencia hacia APIs de OpenAI, Anthropic y Gemini y disponibilidad de servicios gestionados Multi-AZ.

---

## 5. Validación documental vs. `requiere prueba práctica` (Compuerta 3.5)

| Bloque técnico | Clasificación | Motivo / Evidencia requerida |
| :--- | :--- | :--- |
| Licencias, compatibilidad y *upstream* | `Validación documental` | Aprobado en Sección 1 (Valkey 8 + `pypdf` + `python-docx` + Apache-2.0 defaults). |
| Esquema de sesiones, CSRF y AES-256-GCM | `Validación documental` | Estándares maduros; se verifican con pruebas unitarias/integración en implementación. |
| Restricciones de APIs Anthropic/OpenAI/Gemini | `Validación documental` | Documentadas; se verifican con adaptadores y *mocks* de contrato + prueba real opcional si hay API key. |
| **Ollama en Docker + SSE + cancelación real** | **`requiere prueba práctica`** | Validar RAM/CPU real, TTFT con `qwen2.5` + `nomic-embed-text` y corte real `< 500 ms`. |
| **Documentos hostiles + `pgvector` HNSW + RRF** | **`requiere prueba práctica`** | Comprobar `pypdf`/`python-docx` con PDF corrupto, DOCX *zip-bomb* simulado, *prompt injection* y consulta híbrida real. |

### Alcance de la Compuerta 3.5 — Piloto técnico ejecutable
Antes de construir la plataforma completa, se ejecutarán y documentarán en `docs/validation/` dos pilotos cortos y reproducibles:
1. **Piloto P1 (Ollama + cancelación):** levantar `ollama` y `valkey` en Docker, medir `TTFT`, tokens/s y RAM/CPU, y verificar cancelación cooperativa de streaming.
2. **Piloto P2 (Documentos hostiles + `pgvector`):** procesar un PDF real, un PDF corrupto, un DOCX válido, un DOCX sobre el límite anti-*zip-bomb* y un TXT con *prompt injection* oculto; confirmar almacenamiento vectorial e indexación híbrida RRF en `pgvector`.

---

## 6. Criterios de liberación (Go / No-Go)

- **Go para iniciar código de producto:** Compuertas 1, 2 y 3 aprobadas + Piloto técnico **Compuerta 3.5** (`P1` y `P2`) con resultado `PASÓ` documentado en `docs/validation/`.
- **Go para liberar v1.0:** superación de las **8 puertas del DoD** del Marco Rector Global v1.2 (requisitos, funcionalidad real, arquitectura/ADRs, seguridad, calidad/benchmark, experiencia/8 estados/WCAG 2.1 AA, operación/RPO-RTO y entrega editorial bilingüe con SVGs y capturas Retina 2×).

> [!NOTE]
> **Estado de cierre:** Compuerta 3 auditada, refinada (`v1.1`) y **aprobada**. El harness reproducible del **Piloto técnico ejecutable (Compuerta 3.5)** queda listo en `docs/validation/pilot/` (`docker-compose.pilot.yml`, `requirements-pilot.txt`, `pilot_p1_ollama_cancel.py`, `pilot_p2_docs_pgvector.py`).
