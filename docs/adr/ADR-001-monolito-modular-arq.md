# ADR-001: Monolito modular en FastAPI + ARQ

- **Estado:** Aprobado
- **Fecha:** 2026-12-22
- **Contexto:** Aether requiere módulos bien separados (identidad, conversaciones, agentes, RAG, documentos, memoria y administración) sin la sobrecarga operativa de microservicios.
- **Decisión:** Adoptar un monolito modular en Python/FastAPI acompañado de workers asíncronos ARQ sobre Valkey.
- **Consecuencias:** Menor complejidad de despliegue y debugging; fronteras internas claras por módulo que permiten extraer servicios en el futuro si el tráfico lo justifica.
