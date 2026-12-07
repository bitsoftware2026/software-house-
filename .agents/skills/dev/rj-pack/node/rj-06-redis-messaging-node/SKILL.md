---
name: rj-06-redis-messaging-node
description: Caching Redis por tenant_id com TTL, Rate Limiting distribuído, Transactional Outbox -> Redis Streams e Workers BullMQ com retries+jitter, timers SLA e DLQ para web/node.yaml (@rj).
---

# Sub-Skill Node: Redis Caching & BullMQ Messaging (`rj-06-redis-messaging-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (`ioredis` + `BullMQ`).
- **Herda:** `ADR-004` (Backbone PostgreSQL + Redis), `CAP-01`, `CAP-03`, `CAP-06` (Outbox/Saga), `CAP-08` (Timers SLA), `CAP-10` (Redis Streams), `PAT-006` (Quotas & Filas).

## 2. Padrão Canônico de Execução
1. **Cache Tenant-Scoped & Invalidação:**
   - Toda chave segue o padrão `tenant:{tenant_id}:{domain}:{key}` com **TTL obrigatório** (`SET ... EX`).
   - Aplicar *Cache-Aside* com invalidação determinística na mutação (ou version key por tenant) e jitter no TTL (±10%) para evitar *cache stampede*.
2. **Rate Limiting Distribuído & Circuit Breaker no Redis:**
   - Implementar *Sliding Window* ou *Token Bucket* via script Lua atômico no Redis por IP e por `tenant_id`, retornando `429` + `Retry-After` ao exceder.
   - Persistir estado de abertura de circuit breaker (`cb:{provider}:state`) no Redis para compartilhar proteção entre réplicas Node.js.
3. **Outbox Relay → Redis Streams & Workers BullMQ (`CAP-06`, `CAP-08`, `CAP-10`):**
   - Relay Worker lê `outbox_events` pendentes no PostgreSQL (`FOR UPDATE SKIP LOCKED`) e enfileira no **BullMQ** (ou publica em **Redis Streams** `XADD` para ingestão high-throughput `CAP-10`).
   - Configurar jobs BullMQ com `jobId` determinístico (idempotência), `attempts` limitado, `backoff: { type: 'exponential', delay: 1000 }` (com jitter), `removeOnComplete` e fila/política de **DLQ** para falhas permanentes.
   - Timers de SLA (`CAP-08`) usam `queue.add(..., { delay, jobId: 'sla:' + instanceId })` e removem/tornam no-op ao concluir a etapa antecipadamente.
4. **Propagação de Contexto & *Graceful Shutdown*:**
   - Todo payload de job carrega `tenant_id` e `correlation_id` (`traceparent`) para rastreabilidade end-to-end (`PAT-007`).
   - Listeners `SIGTERM`/`SIGINT` chamam `await worker.close()` antes de encerrar o processo, evitando jobs truncados.

## 3. Anti-Patterns (NUNCA)
- Gravar chave no Redis sem `tenant_id` (em dados multi-tenant) ou sem TTL (vazamento de memória).
- Chamar `queue.add()` diretamente após o commit do banco sem `outbox_events` em fluxos críticos (dual-write).
- Rodar worker BullMQ no mesmo processo HTTP da API em produção (quebra isolamento de carga/bulkhead).

## 4. Gate Determinístico (`@judith`)
- [ ] 100% das chaves Redis de negócio contêm prefixo `tenant:{tenant_id}:` e TTL explícito.
- [ ] Testes comprovam idempotência de consumidor (`processed_events`), disparo de `429` no rate limit e envio para DLQ após exaustão de tentativas.
- [ ] `correlation_id` presente nos logs JSON do worker ao processar job.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Agendar alerta de SLA de 24h (`CAP-08`) com cancelamento se aprovado antes.
- **Saída:** `await slaQueue.add("sla.breach", { tenant_id, instance_id, correlation_id }, { jobId: \`sla:\${tenant_id}:\${instance_id}\`, delay: 86_400_000, attempts: 5, backoff: { type: "exponential", delay: 2000 } })` + na aprovação, `await (await slaQueue.getJob(jobId))?.remove()` e checagem de estado atual no PostgreSQL dentro do processor.

