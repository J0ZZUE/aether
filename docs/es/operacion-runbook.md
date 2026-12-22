# Aether — Runbook de Operación, Secretos y Recuperación

| Metadato | Valor |
| :--- | :--- |
| **Clasificación** | Tier 1 |
| **RPO objetivo** | `≤ 15 min` |
| **RTO objetivo** | `≤ 1 h` |

---

## 1. Rotación de secretos sin downtime (`AES-256-GCM`)

1. Genera una nueva clave de 32 bytes codificada en Base64:
   ```bash
   python -c "import os, base64; print(base64.b64encode(os.urandom(32)).decode())"
   ```
2. Actualiza `AETHER_ENCRYPTION_KEYS` conservando la clave anterior:
   ```env
   AETHER_ENCRYPTION_KEYS=v1:<CLAVE_ANTERIOR>,v2:<CLAVE_NUEVA>
   AETHER_ACTIVE_ENCRYPTION_KEY_ID=v2
   ```
3. Reinicia `api` y `worker`. Los nuevos secretos se cifrarán con `v2` mientras los antiguos siguen descifrándose con `v1`.

## 2. Rotación de `AETHER_JWT_SECRET` y revocación global de sesiones

```sql
UPDATE sessions SET revoked_at = NOW() WHERE revoked_at IS NULL;
```
Después reemplaza `AETHER_JWT_SECRET` y reinicia `api`. Todos los usuarios deberán autenticarse nuevamente.

## 3. Respaldo y prueba de restauración (PostgreSQL + `pgvector`)

```bash
# Respaldo
docker exec aether-postgres pg_dump -U aether -d aether -Fc > backup_aether.dump

# Restauración de prueba en base temporal
docker exec aether-postgres createdb -U aether aether_restore_test
docker exec -i aether-postgres pg_restore -U aether -d aether_restore_test < backup_aether.dump
docker exec aether-postgres dropdb -U aether aether_restore_test
```

## 4. Arquitectura Cloud de Referencia y FinOps
- **VPC privada:** subredes públicas (ALB + TLS) y privadas (`api`, `worker`).
- **Servicios gestionados:** RDS PostgreSQL + `pgvector` Multi-AZ, ElastiCache Valkey/Redis, S3/R2 con cifrado KMS y Secrets Manager.
- **Escenarios:** *Local productivo (`USD 0`)* con Docker Compose + Ollama vs. *Cloud Tier 1* Multi-AZ con cuotas FinOps activas por espacio.
