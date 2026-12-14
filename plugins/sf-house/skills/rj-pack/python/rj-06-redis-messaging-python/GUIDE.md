---
name: rj-06-redis-messaging-python
description: Caching Redis (redis.asyncio) por tenant_id com TTL, Rate Limiting distribuído, Transactional Outbox -> Redis Streams e Workers ARQ/Celery com retries+jitter, timers SLA e DLQ para web/python.yaml (@rj).
---

# Sub-Skill Python: Redis Caching & ARQ/Celery Messaging (`rj-06-redis-messaging-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (`redis.asyncio` + `ARQ` ou `Celery` sobre broker Redis).
- **Herda:** `ADR-004` (Backbone PostgreSQL + Redis), `CAP-01`, `CAP-03`, `CAP-06` (Outbox/Saga), `CAP-08` (Timers SLA), `CAP-10` (Redis Streams), `PAT-006` (Quotas & Filas).

## 2. Padrão Canônico de Execução
1. **Cache Assíncrono Tenant-Scoped (`redis.asyncio`):**
   - Toda chave segue `tenant:{tenant_id}:{domain}:{key}` com `ex=ttl_seconds` obrigatório (nunca gravar chave de negócio sem expiração).
   - Aplicar *Cache-Aside* com invalidação explícita em mutações e jitter de ±10% no TTL contra *cache stampede*.
2. **Rate Limiting Distribuído & Circuit Breaker no Redis:**
   - Implementar *Sliding Window* via script Lua atômico no Redis por IP e `tenant_id`, retornando `429 Too Many Requests` + `Retry-After`.
   - Compartilhar estado de circuit breaker (`cb:{provider}:state`) no Redis entre réplicas Uvicorn/Gunicorn e usar `httpx.AsyncClient` com timeouts explícitos (`ADR-004`).
3. **Outbox Relay → Redis Streams & Workers ARQ/Celery (`CAP-06`, `CAP-08`, `CAP-10`):**
   - Relay Worker lê `outbox_events` pendentes no PostgreSQL (`with_for_update(skip_locked=True)`) e despacha para **ARQ** (`redis.enqueue_job(..., _job_id=event_id)`) ou **Redis Streams** (`xadd` para ingestão de alto volume `CAP-10`).
   - Configurar retentativas limitadas com *exponential backoff + jitter* (`Retry(defer=...)` no ARQ ou `autoretry_for` + `retry_jitter=True` no Celery) e encaminhamento explícito para **DLQ** no Redis após falhas permanentes.
   - Timers de SLA (`CAP-08`) usam `_defer_by=timedelta(...)` + `_job_id=f"sla:{tenant_id}:{instance_id}"`, validando o estado atual no PostgreSQL antes de disparar o alerta (idempotente se já concluído).
4. **Propagação de Contexto & *Graceful Shutdown*:**
   - Todo job recebe `tenant_id` e `correlation_id` (`traceparent`) vinculados ao logger estruturado (`structlog` / `contextvars`).
   - Workers tratam `SIGTERM` drenando jobs em voo e fechando conexões PostgreSQL/Redis limpa e deterministicamente.

## 3. Anti-Patterns (NUNCA)
- Usar cliente `redis` síncrono bloqueante dentro de corrotinas `async def` do FastAPI ou ARQ.
- Publicar evento na fila diretamente após `commit()` sem `outbox_events` em operações financeiras/críticas.
- Armazenar chave Redis sem prefixo `tenant_id` (em dados de cliente) ou sem TTL.

## 4. Gate Determinístico (`@judith`)
- [ ] 100% das chaves Redis de domínio contêm `tenant:{tenant_id}:` e TTL obrigatório.
- [ ] Testes comprovam idempotência de consumidor (`processed_events`), bloqueio `429` no rate limit e encaminhamento para DLQ após exaustão de retries.
- [ ] `correlation_id` propagado da rota FastAPI até os logs JSON do worker ARQ/Celery.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Consumidor assíncrono de indexação RAG (`CAP-07`) com retry e DLQ.
- **Saída:** Task ARQ `async def index_document(ctx, *, tenant_id: str, document_id: str, correlation_id: str)` verificando `processed_events`, gerando chunks/embeddings em lote com timeout explícito, usando `raise Retry(defer=backoff_with_jitter(ctx["job_try"]))` em erro transitório e gravando em `dlq:rag_index` ao atingir `max_tries`.

