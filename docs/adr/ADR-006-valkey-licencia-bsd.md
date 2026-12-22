# ADR-006: Valkey 8 (BSD-3-Clause) en sustitución de Redis 7.4+

- **Estado:** Aprobado
- **Fecha:** 2026-12-22
- **Contexto:** Redis 7.4+ adoptó licencias RSALv2/SSPLv1 con restricciones para proveedores SaaS.
- **Decisión:** Adoptar **Valkey 8** (`valkey/valkey:8-alpine`, BSD-3-Clause), 100% compatible vía protocolo RESP con `ARQ` y `redis-py`.
- **Consecuencias:** Elimina riesgo de licencia SaaS manteniendo compatibilidad total (validado en Piloto P1).
