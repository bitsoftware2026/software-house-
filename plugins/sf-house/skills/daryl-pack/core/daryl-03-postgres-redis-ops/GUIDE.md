---
name: daryl-03-postgres-redis-ops
description: Operação de infraestrutura do backbone canônico PostgreSQL (pgvector/PostGIS/PgBouncer) + Redis (TTL/eviction/AOF/DLQ), docker-compose padronizado e rotina de backup criptografado + teste de restore para @daryl.
---

# Sub-Skill Core: PostgreSQL & Redis Ops (`daryl-03-postgres-redis-ops`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-004` (Backbone PostgreSQL + Redis, *zero infra bloat*), `CAP-06..10`, `PAT-006`, `PAT-007`, `PAT-008`.
- **Aplica-se a:** `web/node.yaml` e `web/python.yaml` (monostack ou multi-stack).

## 2. Padrão Canônico de Execução
1. **Topologia `docker-compose.yml` Padronizada (Zero Brokers Extras no MVP):**
   - Declarar serviços isolados em rede interna privada (`backend_net`), expondo apenas o reverse proxy/API necessária:
     - `postgres`: imagem com suporte a `pgvector` e `PostGIS` quando exigido pelos `CAP-*`, volume nomeado, `healthcheck: ["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d $$POSTGRES_DB"]`.
     - `redis`: versão LTS pinada, senha obrigatória (`requirepass`), AOF habilitado (`appendonly yes`) quando usado para filas/Streams (`BullMQ`/`ARQ`/`CAP-06`/`CAP-10`) e `healthcheck: ["CMD", "redis-cli", "ping"]`.
     - `api` e `worker`: containers distintos (`depends_on` com `condition: service_healthy`), impedindo que jobs pesados de IA/mídia degradem a latência HTTP (`< 300ms`).
2. **Gestão de Conexões PostgreSQL & Higiene de Tabelas:**
   - Em produção multi-réplica, rotear conexões pelo **PgBouncer / Supabase Transaction Pooler** e limitar `connection_limit` / `pool_size` por container para nunca estourar `max_connections`.
   - Agendar manutenção/expurgo periódico de `outbox_events` já publicados, `processed_events` antigos e partições expiradas de `event_logs` (`CAP-06`, `CAP-10`).
3. **Política de Memória & Isolamento no Redis (`ADR-004`):**
   - Separar instância/DB lógico de **Cache Puro** (`maxmemory-policy allkeys-lru` ou `volatile-lru`) de **Filas/Streams/Rate-Limit** (`noeviction` para não descartar jobs pendentes ou DLQ silenciosamente), monitorando uso de memória (`> 80%` dispara alerta).
4. **Backups Criptografados & Teste de Restore (`PAT-008`):**
   - Snapshot diário automatizado do PostgreSQL (`pg_dump` / PITR cifrado com AES-256) enviado para bucket isolado com retenção definida pela vertical (ex.: 5 anos em `VERT-fintech` / `VERT-accountech`).
   - Documentar e automatizar **teste periódico de restore** em banco temporário isolado em `docs/RUNBOOK.md` (*backup não testado não é backup*).

## 3. Anti-Patterns (NUNCA)
- Subir Kafka, RabbitMQ, MongoDB ou Elasticsearch no `docker-compose.yml` sem `ADR-00X` aprovado (`ADR-004`).
- Expor portas `5432` (PostgreSQL) ou `6379` (Redis) para a internet pública (`0.0.0.0`) em produção.
- Usar `allkeys-lru` na mesma instância Redis que armazena filas BullMQ/ARQ ou DLQ (causa perda silenciosa de jobs).

## 4. Gate Determinístico (`@judith`)
- [ ] `docker compose config` valida sem erros; `postgres` e `redis` possuem healthchecks e rede privada sem portas públicas em prod.
- [ ] Limites de pool PostgreSQL e política de persistência/memória do Redis estão explícitos na config e no `docs/RUNBOOK.md`.
- [ ] Procedimento automatizável de backup criptografado + comando de restore testável presentes no `docs/RUNBOOK.md`.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`ADR.md`):** Micro-serviço LegalTech com `CAP-07` (`pgvector`) + `CAP-06` (Outbox/Redis).
- **Saída:** `docker-compose.yml` com `pgvector/pgvector:pg16` (rede interna + `pg_isready`), `redis:7.4-alpine` (`--appendonly yes --maxmemory-policy noeviction`), containers separados `api` e `worker`, e seção de restore `pg_restore` no `docs/RUNBOOK.md`.

