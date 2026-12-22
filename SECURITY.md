# Política de Seguridad — Aether

## Reporte responsable de vulnerabilidades
Si detectas una vulnerabilidad de seguridad (aislamiento entre espacios, CSRF, SSRF, *prompt injection*, manejo de secretos o archivos hostiles), **no abras un issue público**. Reporta el hallazgo de forma privada al equipo mantenedor con pasos de reproducción y versión afectada.

## Controles implementados desde el diseño
- **Identidad y sesiones:** Argon2id, Access Token JWT corto (`15 min`) y Refresh Token opaco rotatorio (`7 días`, hash SHA-256) en cookies `HttpOnly; SameSite=Lax` + protección **CSRF *double-submit***.
- **Secretos en reposo:** API keys de proveedores LLM cifradas con **AES-256-GCM** (`KeyVault` multi-clave para rotación sin caída). La API solo expone la máscara (`sk-...abcd`).
- **Defensa de red:** Validación **SSRF post-DNS** en `base_url` de proveedores OpenAI-compatible (bloquea loopback, RFC1918, link-local y metadata cloud `169.254.169.254`).
- **OWASP Top 10 for LLM Applications:**
  - *Prompt injection* indirecto: fragmentos RAG encapsulados en `<retrieved_context untrusted="true">`.
  - *Excessive agency:* política *default-deny* por agente y por rol para las 6 herramientas permitidas (`calculator` vía AST seguro, sin `eval()`).
- **Seguridad de archivos:** extensión permitida (`.pdf`, `.md`, `.txt`, `.docx`), límite `25 MB`, *magic bytes* y protección anti-*zip-bomb* (`500` entradas / `50 MB` descomprimidos).
- **Cadena de suministro:** imágenes Docker *non-root* con versión fija, Dependabot semanal, escaneo Trivy y generación de **SBOM CycloneDX** en CI.
