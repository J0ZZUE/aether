# ADR-002: PostgreSQL + pgvector con búsqueda híbrida RRF

- **Estado:** Aprobado
- **Fecha:** 2026-12-22
- **Contexto:** Mantener una base relacional separada de una base vectorial duplica sincronización, respaldos y riesgo de fuga entre espacios.
- **Decisión:** Usar PostgreSQL 16 + `pgvector` (índice HNSW) combinado con búsqueda léxica `tsvector` mediante Reciprocal Rank Fusion (RRF, k=60).
- **Consecuencias:** Transacciones ACID, aislamiento estricto por `workspace_id` y un único sistema para backups RPO/RTO.
