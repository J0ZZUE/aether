# ADR-003: Sesiones JWT corto + Refresh opaco HttpOnly + CSRF

- **Estado:** Aprobado
- **Fecha:** 2026-12-22
- **Contexto:** Se requiere seguridad contra XSS, robo de tokens y revocación inmediata de sesiones.
- **Decisión:** Access Token JWT de 15 min + Refresh Token opaco rotatorio de 7 días (hash SHA-256 en BD) en cookies `HttpOnly; Secure; SameSite=Lax`, con protección CSRF *double-submit*.
- **Consecuencias:** El cliente JS nunca accede a tokens sensibles; CSRF pasa a ser `APLICABLE` y obligatorio en endpoints mutantes.
