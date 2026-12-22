# Aether — Evidencia de Piloto Técnico Ejecutable (Compuerta 3.5)

| Metadato | Valor |
| :--- | :--- |
| **Proyecto** | `Aether` — Ecosistema modular de inteligencia artificial |
| **Documento** | Compuerta 3.5 — Piloto técnico ejecutable (P1 y P2) |
| **Versión** | `1.0` |
| **Fecha** | `2026-12-22` |
| **Docker Engine** | `29.10.1` |
| **Python (host/venv)** | `3.13` (`httpx 0.29.0`, `redis 5.3.1`, `psycopg 3.3.10`, `pgvector 0.5.1`, `pypdf 5.9.0`, `python-docx 1.2.0`) |
| **Dependencia** | [Compuerta 3 — Paquete de validación técnica (v1.1)](../es/compuerta-3-validacion-tecnica.md) |
| **Estado** | **PASÓ** (*Go para iniciar código de producto*) |

---

## Resumen ejecutivo

Se ejecutaron de extremo a extremo los dos pilotos marcados como **`requiere prueba práctica`** en la Compuerta 3 sobre contenedores reales de **Docker** (`Valkey 8`, `PostgreSQL 16 + pgvector` y `Ollama 0.5.7`) y modelos locales con licencia **Apache-2.0** (`nomic-embed-text` y `qwen2.5:0.5b`). **Todas las verificaciones resultaron `PASÓ`** (`P1_EXIT=0`, `P2_EXIT=0`).

> [!IMPORTANT]
> **Veredicto Go / No-Go:** **GO**. Las Compuertas 1, 2, 3 y 3.5 están completadas y aprobadas con evidencia real ejecutable. El proyecto queda habilitado para iniciar la fase de **código de producto**.

---

## 1. Resultados reales — Piloto P1 (Ollama + Valkey Pub/Sub + Cancelación)

| Prueba | Modelo / Servicio | Resultado medido | Estado |
| :--- | :--- | :--- | :---: |
| Conectividad Valkey (protocolo RESP) | `valkey/valkey:8-alpine` (`127.0.0.1:16379`) | `PING: OK` | `PASÓ` |
| Generación de embeddings | `nomic-embed-text:latest` (Apache-2.0) | `dim = 768`, `latency = 646.3 ms` | `PASÓ` |
| Streaming SSE + Cancelación cooperativa | `qwen2.5:0.5b` (Apache-2.0) + Pub/Sub `cancel:{run_id}` | `ttft = 1874.3 ms`, `tokens = 5`, `cancelled = True`, **`cancel_latency = 15.4 ms`** (SLO `< 500 ms`) | `PASÓ` |

---

## 2. Resultados reales — Piloto P2 (Documentos hostiles + `pgvector` HNSW + RRF)

| Prueba | Entrada / Control validado | Resultado | Estado |
| :--- | :--- | :--- | :---: |
| PDF válido | *Magic bytes* `%PDF-` + lectura `pypdf 5.9.0` | `1 página` leída correctamente | `PASÓ` |
| PDF corrupto | Cabecera `%PDF-1.4` truncada con `strict=True` | Rechazado limpiamente sin caída | `PASÓ` |
| DOCX válido | Extracción con `python-docx 1.2.0` | Texto extraído correctamente | `PASÓ` |
| DOCX *zip-bomb* simulado | Archivo ZIP de `505` entradas (límite: `500`) | Bloqueado antes de extraer (`exceeds_max_entries:505`) | `PASÓ` |
| *Prompt injection* indirecto | Texto hostil encapsulado | `<retrieved_context untrusted="true" chunk_id="chk-inj-1">` | `PASÓ` |
| RAG híbrido + aislamiento | `pgvector` HNSW + `tsvector` + **RRF (k=60)** filtrado por `workspace_id = 'ws-a'` | `ids = ['chunk-a1']` (cero fuga desde `ws-b`) | `PASÓ` |

---

## 3. Consumo real de recursos (`docker stats --no-stream`)

| Contenedor | CPU % | Memoria usada / límite | Mem % |
| :--- | :---: | :---: | :---: |
| `aether-pilot-valkey` | `0.26%` | `7.617 MiB / 256 MiB` | `2.98%` |
| `aether-pilot-postgres` | `0.04%` | `78.33 MiB / 512 MiB` | `15.30%` |
| `aether-pilot-ollama` | `0.00%` | `1.818 GiB / 4 GiB` | `45.44%` |

---

## 4. Hallazgos prácticos y ajustes incorporados

1. **Conflictos de puertos locales en host:** `127.0.0.1:6379` y `127.0.0.1:6380` estaban ocupados en la máquina de desarrollo; para el piloto se remapeó Valkey a `16379` y PostgreSQL a `15432`. En el `docker-compose.yml` productivo del repositorio, los puertos de Valkey/PostgreSQL/Ollama deben ser configurables vía `.env` (y sin exposición innecesaria en producción).
2. **Cancelación cooperativa sobresaliente:** el patrón `SUBSCRIBE` + `asyncio.Event` local cortó la generación de Ollama en **`15.4 ms`**, muy por debajo del presupuesto de `500 ms` (p95).
3. **Cold start en local:** el `TTFT` de `1874.3 ms` en la primera llamada con `qwen2.5:0.5b` refleja la carga inicial en RAM (`1.818 GiB`). Conviene mantener un *warmup* opcional y documentar en UI la primera carga del modelo local.
4. **Limpieza:** los contenedores temporales del piloto se detuvieron y eliminaron con `docker compose down`, conservando el volumen `pilot_ollama_models` para reutilizar los pesos ya descargados.

---

## 5. Archivos reproducibles del piloto

- [`docs/validation/pilot/docker-compose.pilot.yml`](./pilot/docker-compose.pilot.yml)
- [`docs/validation/pilot/requirements-pilot.txt`](./pilot/requirements-pilot.txt)
- [`docs/validation/pilot/pilot_p1_ollama_cancel.py`](./pilot/pilot_p1_ollama_cancel.py)
- [`docs/validation/pilot/pilot_p2_docs_pgvector.py`](./pilot/pilot/pilot_p2_docs_pgvector.py)
