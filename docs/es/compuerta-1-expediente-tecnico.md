# Aether — Expediente Técnico Integral (Compuerta 1)

| Metadato | Valor |
| :--- | :--- |
| **Proyecto** | `Aether` — Ecosistema modular de inteligencia artificial |
| **Documento** | Compuerta 1 — Expediente técnico integral |
| **Versión** | `1.1` |
| **Fecha** | `2026-12-22` |
| **Clasificación** | **Tier 1** — *Alta criticidad / Operación completa* |
| **Marco Rector** | Marco Rector Global de Ingeniería de Software v1.2 |
| **Repositorio objetivo** | `c:\Users\Jossue\Documents\GitHub\aether` |
| **Estado** | **Aprobada** (auditada y refinada antes de Compuerta 2) |

---

## Resumen ejecutivo

**Aether** es una plataforma modular de inteligencia artificial orientada a uso real que unifica modelos locales (**Ollama**) y proveedores externos (**OpenAI-compatible**, **Anthropic** y **Google Gemini**), orquestación de agentes con permisos granulares, ingestión segura de documentos (**PDF, Markdown, TXT y DOCX**), recuperación aumentada por generación (**RAG**) con citas verificables, memoria configurable y espacios de trabajo aislados por usuario y organización.

Este documento constituye la **Compuerta 1** del Marco Rector Global v1.2. Define visión, alcance funcional, *Non-Goals*, dirección visual/UX, inventario de pantallas obligatorias y el desglose completo de ingeniería de detalle en 10 puntos. **No se escribirá código de producto** hasta aprobar las Compuertas 1, 2 y 3 (más el Piloto técnico ejecutable de la Compuerta 3.5 para los componentes marcados como *requiere prueba práctica*).

> [!IMPORTANT]
> **Por qué Aether es Tier 1:** Maneja aislamiento multi-espacio, credenciales cifradas de proveedores LLM, procesamiento asíncrono de archivos no confiables, agentes con herramientas, streaming con cancelación real y mitigación explícita contra **OWASP Top 10 for LLM Applications** (especialmente *prompt injection* directo e indirecto).

---

## 1. Visión, problema y usuarios objetivo

### 1.1 Problema que resuelve
Los equipos y desarrolladores suelen depender de múltiples interfaces desconectadas para usar modelos locales y comerciales, sin control centralizado sobre costos, trazabilidad de fuentes RAG, permisos de herramientas ni aislamiento de documentos privados.

### 1.2 Visión
Proveer un único ecosistema auto-alojable (y listo para nube) que opere **100% local con Ollama** cuando se requiera privacidad o cero costo de API, y que escale sin fricción a proveedores externos bajo políticas estrictas de seguridad, cuotas y observabilidad.

### 1.3 Usuarios objetivo
- **Ingenieros de software / IA:** prueban modelos, construyen agentes con herramientas acotadas y consultan documentación técnica con citas exactas.
- **Analistas y equipos de conocimiento:** cargan documentos internos en espacios aislados y hacen consultas trazables.
- **Administradores de plataforma:** gestionan usuarios, roles, límites de tokens/costos, estado de proveedores y auditoría.

---

## 2. Alcance funcional v1.0 (9 módulos)

| Módulo | Responsabilidades en v1.0 |
| :--- | :--- |
| **1. Identidad** | Registro, login, recuperación, sesiones seguras, gestión de usuarios, roles (RBAC) y permisos. |
| **2. Conversaciones** | Chats persistentes, historial, selección de modelo/agente, archivos adjuntos, streaming SSE y cancelación en vivo. |
| **3. Modelos** | Registro, configuración segura de API keys, health checks y selección. Soporte completo: **Ollama** (local), **OpenAI-compatible**, **Anthropic** y **Google Gemini**. |
| **4. Agentes** | Instrucciones del sistema, selección de modelo/colecciones, flujos de ejecución y **herramientas seguras acotadas**: `rag_search`, `memory_read`, `memory_write`, `document_read`, `calculator`, `datetime_utc`, con control granular *default-deny*. |
| **5. Documentos** | Carga segura (validación MIME, tamaño y *magic bytes*), extracción de texto, fragmentación (*chunking*) e indexación asíncrona para **PDF, Markdown, TXT y DOCX**. |
| **6. RAG** | Recuperación semántica/híbrida en `pgvector` y generación de respuestas con **referencias verificables** (documento, página/sección y fragmento exacto). |
| **7. Memoria** | Memoria de sesión y memoria persistente configurable por usuario/espacio, con inspección, edición y borrado explícito. |
| **8. Espacios** | Proyectos, carpetas y colecciones de documentos con aislamiento estricto por usuario y espacio de trabajo. |
| **9. Administración** | Dashboard de consumo de tokens/costos, cuotas/límites, salud y *circuit breaker* de proveedores, y registro de auditoría de operaciones sensibles. |

---

## 3. Fuera de alcance (*Non-Goals* de v1.0)

Para proteger el foco y la seguridad de v1.0, quedan explícitamente **fuera de alcance**:
- Ejecución arbitraria de código, terminal o scripts dentro de herramientas de agentes.
- Navegación web en vivo o *scraping* externo ejecutado por agentes.
- Entrenamiento o *fine-tuning* de modelos LLM.
- Colaboración simultánea en tiempo real estilo CRDT.
- Aplicaciones móviles nativas (iOS/Android); v1.0 es aplicación web *responsive*.
- OCR de imágenes escaneadas, transcripción de audio o procesamiento de video.

---

## 4. Dirección artística, UX y pantallas obligatorias

### 4.1 Identidad visual propia
- **Estética:** Editorial técnica sobria de alta legibilidad, inspirada en el nivel de acabado de iOS/macOS, evitando plantillas moradas genéricas. `Liquid Glass` se usa de forma **selectiva** (barras flotantes, overlays, modales), priorizando superficies limpias y contraste en paneles densos (chat, citas RAG, auditoría).
- **Temas completos:** Modo claro y modo oscuro diseñados mediante tokens semánticos propios (nunca inversión automática de colores).
- **Accesibilidad:** Estándar mínimo verificable **WCAG 2.1 AA** (contraste ≥ 4.5:1 en texto normal, foco visible, navegación completa por teclado y soporte a `prefers-reduced-motion`).
- **Paridad en Acceso y Onboarding:** *Login, Registro, Recuperación y Configuración inicial* comparten la misma calidad visual, microinteracciones y validación en tiempo real que el resto del producto.

### 4.2 Ocho estados operativos obligatorios por módulo
Cada vista de Aether implementa explícitamente:
1. **Cargando:** *skeletons* o progreso real (porcentaje/etapa en ingesta).
2. **Vacío:** causa clara + acción primaria siguiente.
3. **Error:** mensaje comprensible + acción de recuperación/reintento.
4. **Sin permisos:** bloqueo explícito en UI y reforzado en backend (`403 Forbidden`).
5. **Desconectado / degradado:** indicador de estado en vivo y antigüedad de datos.
6. **Resultado parcial:** qué documentos/fragmentos se procesaron y cuáles fallaron.
7. **Fallo no destructivo:** una re-indexación o ejecución fallida nunca borra ni sobrescribe el último resultado válido.
8. **Ejecución en progreso:** procesamiento asíncrono con actualización en vivo sin bloquear la UI.

### 4.3 Inventario de pantallas obligatorias
1. **Acceso y Onboarding:** Login, Registro, Recuperación de contraseña y Wizard inicial (creación de primer espacio + selección de proveedor local o externo).
2. **Workspace principal (Chat):** Selector de espacio/modelo/agente, streaming en tiempo real, botón de **cancelar**, panel lateral colapsable de **citas RAG verificables** y trazabilidad de herramientas.
3. **Espacios y Colecciones:** CRUD de espacios, carpetas y colecciones, miembros y permisos.
4. **Documentos:** Zona de carga segura, estado por archivo (cola/extracción/chunking/indexado/error parcial), vista previa de fragmentos y reintento no destructivo.
5. **Agentes:** Constructor/editor de instrucciones, selección de colecciones y matriz de permisos por herramienta.
6. **Modelos y Proveedores:** Configuración de Ollama, OpenAI-compatible, Anthropic y Gemini, prueba de conexión, latencia y *fallback*.
7. **Memoria:** Inspección, filtrado, edición y borrado de recuerdos persistentes por usuario/espacio.
8. **Administración y Auditoría:** Consumo de tokens/costos, límites/cuotas por espacio/usuario, estado de proveedores y log de auditoría filtrable.

---

## 5. Ingeniería de detalle (10 puntos)

### 5.1 Investigación de tecnologías y alternativas

| Capa | Elección | Alternativas evaluadas | Justificación técnica |
| :--- | :--- | :--- | :--- |
| **Backend API** | Python + FastAPI | NestJS, Spring Boot | Ecosistema nativo de IA/RAG, tipado con Pydantic v2, soporte async para SSE y cancelación. |
| **Frontend Web** | React + TypeScript | Next.js, Vue | SPA modular rápida, control total de estado de streaming, ecosistema sólido de accesibilidad y pruebas (Vitest/Playwright). |
| **BD + Vectores** | PostgreSQL + `pgvector` | Qdrant, Chroma | Fuente única transaccional para datos relacionales, aislamiento por espacio y embeddings (evita sincronizar dos BD). |
| **Cola / Caché** | Redis | RabbitMQ, Kafka | Suficiente para colas de ingesta con reintentos/DLQ, caché de estado y *rate limiting* con baja complejidad operativa. |
| **Object Storage** | MinIO (local) / S3 (cloud) | Disco local | Almacenamiento desacoplado, reproducible en local y migrable a nube sin cambiar código. |
| **Motor LLM local** | Ollama | llama.cpp directo, vLLM | Instalación sencilla, gestión de modelos de chat y embeddings, API estable y buen soporte en local. |

### 5.2 Requisitos funcionales (RF), no funcionales (RNF) y aplicabilidad

#### Requisitos funcionales principales
| ID | Requisito | Criterio de aceptación verificable |
| :--- | :--- | :--- |
| **RF-01** | Gestión de identidad y RBAC | Dado un usuario sin rol adecuado, cuando accede a un recurso restringido, el backend responde `403` y la UI muestra estado *sin permisos*. |
| **RF-02** | Configuración de múltiples proveedores | Se pueden registrar y activar al menos **dos proveedores** (ej. Ollama local + OpenAI-compatible/Anthropic/Gemini) con prueba de salud exitosa. |
| **RF-03** | Operación 100% local | Con acceso externo bloqueado, el usuario puede crear un chat, consultar RAG y recibir respuestas usando solo Ollama. |
| **RF-04** | Persistencia de conversaciones | Al reiniciar los servicios Docker, los mensajes, metadatos y trazabilidad permanecen íntegros. |
| **RF-05** | Carga y procesamiento de documentos | Al subir un PDF, MD, TXT o DOCX válido, se valida, almacena, fragmenta e indexa de forma asíncrona actualizando su estado en vivo. |
| **RF-06** | RAG con citas verificables | Toda respuesta apoyada en RAG incluye referencias clicables con documento, sección/página y fragmento exacto recuperado. |
| **RF-07** | Agentes con permisos granulares | Si una herramienta no está habilitada para el agente o el usuario carece de permiso, la invocación es rechazada en backend y registrada en auditoría. |
| **RF-08** | Memoria configurable | El usuario puede activar/desactivar la memoria persistente, inspeccionar entradas guardadas y eliminarlas de forma definitiva. |
| **RF-09** | Administración y cuotas | El administrador puede fijar límites de tokens/costo por espacio y consultar eventos de auditoría filtrados en UTC. |

#### Requisitos no funcionales (RNF)
| ID | Requisito | Objetivo verificable |
| :--- | :--- | :--- |
| **RNF-01** | Streaming de respuestas | Envío incremental por SSE sin bloquear el hilo principal. |
| **RNF-02** | Cancelación real | `POST /api/v1/runs/{run_id}/cancel` detiene la generación en proveedor/Ollama en `< 500 ms` (p95) y libera recursos. |
| **RNF-03** | Límites de tokens y costos | Rechazo preventivo (`429` o alerta de cuota) cuando se alcanza el límite configurado. |
| **RNF-04** | Aislamiento estricto | Ninguna consulta de API, RAG o memoria cruza datos entre `workspace_id` o usuarios no autorizados. |
| **RNF-05** | Seguridad de herramientas | Política *default-deny* y validación estricta de parámetros JSON Schema antes de ejecutar cada herramienta. |
| **RNF-06** | Protección *prompt injection* | Delimitación explícita de contexto no confiable, instrucciones de sistema blindadas y saneamiento de documentos. |
| **RNF-07** | Trazabilidad | Cada respuesta guarda `model`, `provider`, `tokens_in/out`, `latency_ms`, `tool_calls` y `chunk_ids`. |
| **RNF-08** | Resiliencia de proveedores | *Timeouts*, reintentos con *backoff*, *circuit breaker* y degradación controlada / *fallback* a modelo local. |

#### Cláusula de aplicabilidad justificada
| Control / Estándar | Estado | Justificación |
| :--- | :--- | :--- |
| OWASP Top 10 + OWASP LLM Top 10 | `APLICABLE` | Superficie web, carga de archivos, APIs y agentes LLM. |
| Protección CSRF | `NO APLICA` (si se usa Bearer sin cookies) / `APLICABLE` (si se usan cookies `HttpOnly`) | Se cerrará el mecanismo exacto de sesión en Compuerta 2. |
| Observabilidad OpenTelemetry + Prometheus + Grafana | `APLICABLE` | Clasificación Tier 1 (trazabilidad de streaming, RAG y colas). |
| Kubernetes en desarrollo local | `NO APLICA` | Docker Compose cubre el entorno local productivo; K8s queda como opción en Arquitectura Cloud de Referencia. |
| Compatibilidad de navegadores (Chromium/Firefox/Safari) | `APLICABLE` | Aplicación web *responsive* con WCAG 2.1 AA. |

### 5.3 Casos de uso, actores y permisos

#### Casos de uso principales
| ID | Caso de uso | Actor principal | Resultado esperado |
| :--- | :--- | :--- | :--- |
| **CU-01** | Registro, login y onboarding inicial | Nuevo usuario | Cuenta creada, primer espacio configurado y proveedor activo (local o externo). |
| **CU-02** | Carga e indexación de documento | `member` / `workspace_admin` | Archivo validado, almacenado, fragmentado e indexado con estado en vivo. |
| **CU-03** | Chat RAG con streaming y citas | `member` / `workspace_admin` | Respuesta transmitida por SSE con referencias clicables verificables. |
| **CU-04** | Cancelación en vivo de una ejecución | `member` / `workspace_admin` | Generación detenida en backend/proveedor en `< 500 ms` sin perder historial previo. |
| **CU-05** | Ejecución de agente con herramientas | `member` / `workspace_admin` | Solo herramientas autorizadas se ejecutan; las denegadas quedan en auditoría. |
| **CU-06** | Control de cuotas y auditoría | `workspace_admin` / `super_admin` | Límites aplicados preventivamente y eventos sensibles trazables en UTC. |

#### Matriz de roles
| Rol | Alcance | Permisos clave |
| :--- | :--- | :--- |
| `super_admin` | Global | Proveedores globales, cuotas globales, auditoría completa, gestión de usuarios/espacios. |
| `workspace_admin` | Espacio asignado | Miembros del espacio, colecciones, agentes, herramientas permitidas, cuotas del espacio y auditoría local. |
| `member` | Espacio asignado | Chat, subida/consulta de documentos, uso de agentes autorizados, gestión de su memoria. |
| `viewer` | Espacio asignado | Solo lectura en conversaciones/documentos compartidos; sin ejecución de herramientas de escritura (`memory_write`). |

#### Matriz de permisos por herramienta de agente (*default-deny*)
| Herramienta | `super_admin` | `workspace_admin` | `member` | `viewer` |
| :--- | :---: | :---: | :---: | :---: |
| `rag_search` | ✅ | ✅ | ✅ | ✅ (solo lectura) |
| `document_read` | ✅ | ✅ | ✅ | ✅ (solo lectura) |
| `memory_read` | ✅ | ✅ | ✅ (propia/espacio) | ❌ |
| `memory_write` | ✅ | ✅ | ✅ (propia) | ❌ |
| `calculator` | ✅ | ✅ | ✅ | ✅ |
| `datetime_utc` | ✅ | ✅ | ✅ | ✅ |

### 5.4 Arquitectura y justificación

Aether adopta un **monolito modular en FastAPI** (evitando la sobrecarga prematura de microservicios) acompañado de **workers asíncronos** dedicados para el procesamiento de documentos.

```mermaid
flowchart TD
    UI["React + TypeScript Web App"] --> API["FastAPI (Monolito Modular)"]
    API --> ID["Identity & RBAC Module"]
    API --> CONV["Conversation & Run Service"]
    API --> REDIS["Redis (Cola, Cache, Rate Limit)"]
    REDIS --> WORKER["Document Workers (Async + DLQ)"]
    API --> OBJ["Object Storage (MinIO / S3)"]
    WORKER --> OBJ
    WORKER --> PG["PostgreSQL + pgvector"]
    CONV --> ORCH["AI Orchestrator (Cancelable)"]
    ORCH --> RAG["RAG Pipeline + Citations"]
    RAG --> PG
    ORCH --> ADAPT["Model Adapters"]
    ADAPT --> OLLAMA["Ollama (Local)"]
    ADAPT --> EXT["External Providers (OpenAI-compat / Anthropic / Gemini)"]
    ID --> PG
    CONV --> PG
```

- **Flujo correcto de ingesta:** La API valida y guarda el archivo en `Object Storage`, registra el documento en `PostgreSQL` y encola un trabajo en `Redis`. `Document Workers` consume la cola, lee el archivo, extrae/sanea texto, genera *chunks* + embeddings y persiste en `pgvector` con manejo de reintentos y *Dead-Letter Queue* (DLQ).
- **Resiliencia:** Ejecuciones idempotentes con `run_id`, cancelación cooperativa vía señal en Redis/asyncio, *circuit breaker* por proveedor y *fallback* opcional a Ollama.

### 5.5 Base de datos y relaciones

Todas las marcas de tiempo se almacenan en **UTC (ISO 8601)**. Las migraciones se gestionan con **Alembic** de forma reversible (*expand-and-contract* en cambios críticos).

```mermaid
erDiagram
    USERS ||--o{ SESSIONS : opens
    USERS ||--o{ WORKSPACE_MEMBERS : belongs
    WORKSPACES ||--o{ WORKSPACE_MEMBERS : has
    WORKSPACES ||--o{ FOLDERS : organizes
    FOLDERS ||--o{ COLLECTIONS : groups
    COLLECTIONS ||--o{ DOCUMENTS : stores
    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : splits_into
    WORKSPACES ||--o{ CONVERSATIONS : owns
    CONVERSATIONS ||--o{ MESSAGES : includes
    MESSAGES ||--o{ RUNS : tracks
    RUNS ||--o{ RUN_CITATIONS : cites
    DOCUMENT_CHUNKS ||--o{ RUN_CITATIONS : referenced_by
    WORKSPACES ||--o{ AGENTS : defines
    WORKSPACES ||--o{ MEMORIES : retains
    WORKSPACES ||--o{ AUDIT_LOGS : records
```

- **Entidades adicionales:** `model_providers` (con `api_key_encrypted`), `models`, `agent_tools`, `usage_records` (tokens y costos estimados) y `ingestion_jobs`.
- **Aislamiento:** Toda tabla con datos de dominio incluye `workspace_id` indexado y filtrado obligatorio en la capa de repositorio.

### 5.6 Contratos API y eventos

- **Fuente de verdad:** Especificación **OpenAPI 3.1** versionada en `/api/v1/...`.
- **Endpoints principales:**
  - `/api/v1/auth/*` — identidad y sesiones.
  - `/api/v1/workspaces/*` — espacios, miembros y colecciones.
  - `/api/v1/documents/*` — carga, estado, fragmentos y reintento.
  - `/api/v1/models/*` y `/api/v1/providers/*` — configuración y salud.
  - `/api/v1/agents/*` — agentes y matriz de permisos por herramienta.
  - `/api/v1/conversations/*` — chats y mensajes.
  - `POST /api/v1/runs/stream` — streaming **SSE** tipado.
  - `POST /api/v1/runs/{run_id}/cancel` — cancelación inmediata.
  - `/api/v1/memories/*` y `/api/v1/admin/*` — memoria, cuotas y auditoría.
- **Eventos SSE:** `token`, `tool_call`, `tool_result`, `citation`, `usage`, `done`, `cancelled`, `error`.
- **Eventos internos de ingesta (Redis):** `document.uploaded`, `document.extracting`, `document.indexing`, `document.completed`, `document.partial`, `document.failed` (DLQ).

### 5.7 Interfaz, identidad y experiencia
- **Tokens semánticos:** variables CSS para superficie, borde, texto, acento, éxito, advertencia y peligro en modo claro y oscuro.
- **Tipografía:** fuente sans-serif legible para UI y monoespaciada para código, JSON de herramientas e identificadores de citas.
- **Internacionalización y formatos regionales (i18n/l10n):** textos externos preparados para ES/EN, fechas almacenadas en **UTC (ISO 8601)** convertidas a la zona horaria local del usuario en UI, y formatos numéricos/moneda (`USD`) localizados.
- **Ergonomía:** atajos de teclado (`Cmd/Ctrl + K`, `Esc` para cancelar/cerrar, envío accesible), diseño *responsive* y soporte a `prefers-reduced-motion`.

### 5.8 Seguridad, privacidad y amenazas
- **OWASP Web & API:** validación estricta con Pydantic, consultas parametrizadas, RBAC en cada endpoint, *rate limiting* por usuario/IP, encabezados de seguridad y TLS en tránsito.
- **OWASP Top 10 for LLM Applications:**
  - *Prompt Injection* directo e indirecto: separación estructural entre instrucciones de sistema, entrada de usuario y fragmentos recuperados (etiquetados como datos no confiables).
  - *Excessive Agency:* herramientas acotadas, política *default-deny*, límites de iteraciones por ejecución.
  - *Sensitive Information Disclosure:* enmascaramiento de PII y secretos en logs/trazas.
- **Seguridad de archivos:** verificación de *magic bytes*, límite de tamaño, descompresión segura anti-*zip-bomb* en DOCX y extracción aislada sin ejecución de macros ni scripts.
- **Secretos y cadena de suministro:** API keys cifradas en reposo (clave maestra en variable de entorno/secret manager), *lockfiles* verificados, imágenes Docker con versión fija y usuario *non-root*, y **runbook de rotación de secretos y revocación de sesiones**.
- **Privacidad, retención y *disclaimer*:** política explícita de retención y borrado definitivo de documentos, conversaciones y memorias; **versionado de prompts** (`prompt_version`) en agentes para trazabilidad y evaluación; y **aviso visible (*disclaimer*)** indicando que las respuestas generadas por IA deben verificarse contra las citas fuente.

### 5.9 Pruebas, rendimiento/SLOs y aceptación

| Tipo | Alcance |
| :--- | :--- |
| **Unitarias** | Adaptadores de modelos, *chunking*, validadores de herramientas, cuotas (meta: ≥ 80% en lógica crítica). |
| **Integración** | FastAPI + PostgreSQL/`pgvector` + Redis + MinIO + Worker. |
| **E2E (Playwright)** | Login/onboarding, carga de documento, chat RAG con citas, cancelación, permisos de agente y temas claro/oscuro. |
| **Seguridad** | Pruebas de aislamiento entre espacios, *prompt injection* en documentos, archivos malformados, Semgrep, Trivy y Dependabot. |
| **Rendimiento** | Latencia p95 en endpoints críticos, concurrencia de streaming SSE e ingesta de documentos. |
| **Regresión** | Suite automatizada en CI por cada PR para evitar romper flujos o contratos existentes. |
| **Accesibilidad** | Auditoría WCAG 2.1 AA automatizada (`axe`) y navegación completa por teclado. |
| **Compatibilidad** | Verificación en navegadores modernos (Chromium, Firefox, WebKit/Safari) y viewports *desktop/tablet/mobile*. |
| **Benchmark real** | Conjunto reproducible de documentos reales y hostiles (PDF malformado, DOCX manipulado, texto con inyección oculta) y **evaluación RAG** (fidelidad y validez de citas). |

| SLO | Presupuesto objetivo |
| :--- | :--- |
| **API lectura/escritura (p95)** | `< 250 ms` (excluyendo inferencia LLM) |
| **Cancelación de ejecución (p95)** | `< 500 ms` desde la petición hasta el corte |
| **TTFT (*Time To First Token*)** | `< 1.5 s` en proveedores externos; medido y documentado en piloto local para Ollama |
| **Core Web Vitals / UI** | `LCP < 2.5 s`, `INP < 200 ms`, `CLS < 0.1` y streaming fluido sin bloqueo |
| **Arranque local completo** | `< 5 min` con `docker compose up` + seed opcional claramente etiquetado |

### 5.10 Infraestructura, despliegue, mantenimiento y entrega
- **Entorno local productivo:** `docker-compose.yml` con PostgreSQL+`pgvector`, Redis, MinIO, Ollama (perfil opcional GPU/CPU), Backend, Worker, Frontend y *health checks*.
- **Arquitectura Cloud de Referencia:** diagrama y guía de despliegue (VPC privada, secretos administrados, S3, BD gestionada con `pgvector`, escalado de workers y escenarios FinOps).
- **RPO / RTO (Tier 1):** `RPO ≤ 15 min` (respaldos incrementales de BD y versionado de objetos), `RTO ≤ 1 h` con prueba periódica de restauración documentada.
- **Observabilidad y FinOps:** OpenTelemetry, métricas Prometheus, tableros Grafana, logs estructurados JSON sin secretos, límites de gasto y *fallback* local.
- **Gobernanza y entrega:** `SemVer`, `CHANGELOG.md`, `LICENSE`, `NOTICE`, generación de **SBOM**, Dependabot, documentación bilingüe (`README.md` ES / `README.en.md` EN por *milestone*), SVGs adaptativos claro/oscuro y capturas reales **Retina 2× (`2880×1800`)**.

---

## 6. Cierre de Compuerta 1 y transición

### Decisiones a cerrar en Compuerta 2 (Diseño técnico)
1. Mecanismo exacto de sesión y tokens (JWT corto + refresh en cookie `HttpOnly` con CSRF vs. Bearer token).
2. Estrategia de cifrado de API keys (ej. Fernet/AES-GCM con rotación de claves).
3. Librerías exactas de extracción de PDF/DOCX, *chunking*, embeddings por defecto y esquema de *hybrid search*.
4. Formato definitivo de colas Redis (ej. ARQ / Dramatiq / Celery) y política de *backoff* + DLQ.
5. Especificación exacta de los `model_adapters` para Ollama, OpenAI-compatible, Anthropic y Gemini.

### Componentes perfilados como `requiere prueba práctica` (Compuerta 3.5)
1. **Ollama en local + cancelación real de streaming:** medir RAM/CPU/GPU, TTFT real y verificar que cancelar detiene el trabajo en el servidor.
2. **Pipeline de documentos hostiles + `pgvector`:** validar extracción, límites de memoria, rechazo de archivos malformados y mitigación de *prompt injection* indirecto.

> [!NOTE]
> **Estado de cierre:** Compuerta 1 auditada, refinada (v1.1) y **aprobada**. Las decisiones concretas se cierran en la **Compuerta 2 — Paquete de diseño técnico** (`docs/es/compuerta-2-diseno-tecnico.md`).
