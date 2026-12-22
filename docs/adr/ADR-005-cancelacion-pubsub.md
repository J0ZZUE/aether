# ADR-005: Cancelación cooperativa vía Pub/Sub + asyncio.Event

- **Estado:** Aprobado
- **Fecha:** 2026-12-22
- **Contexto:** Consultar Valkey/Redis en cada token degrada rendimiento; el SLO de cancelación es `< 500 ms` (p95).
- **Decisión:** Suscribirse una vez por turno al canal Pub/Sub `cancel:{run_id}` y verificar un `asyncio.Event` local en memoria.
- **Consecuencias:** Validado en el Piloto P1 (`cancel_latency = 15.4 ms` con Ollama local).
