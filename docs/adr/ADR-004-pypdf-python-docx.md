# ADR-004: pypdf y python-docx evitando AGPLv3

- **Estado:** Aprobado
- **Fecha:** 2026-12-22
- **Contexto:** Algunas librerías de PDF (ej. PyMuPDF) usan AGPLv3, generando restricciones para uso comercial o SaaS.
- **Decisión:** Adoptar `pypdf` (BSD-3-Clause) y `python-docx` (MIT) con validación previa de *magic bytes* y límites anti-*zip-bomb*.
- **Consecuencias:** Cero exposición copyleft fuerte en el pipeline de ingestión.
