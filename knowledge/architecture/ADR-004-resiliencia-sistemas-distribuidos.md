# ADR-004: Padrão Global de Resiliência e Sistemas Distribuídos (PostgreSQL + Redis)

## Status
Aceito (v1.0) — Governança Global da Software House (`@rick`, `@rj`, `@daryl`, `@judith`)

## Contexto
À medida que os Micro SaaS da Software House evoluem do Smoke Test para produção multi-tenant e comunicação entre micro-serviços, surgem falhas clássicas de sistemas distribuídos: *dual-write* entre banco e fila, cascatas de timeout em APIs de terceiros (LLMs, gateways, telecom), condições de corrida em estoque/quotas, perda de rastreabilidade entre serviços e sobre-engenharia prematura de infraestrutura (ex.: subir Kafka, Elasticsearch e MongoDB no MVP).

Para equilibrar **alta confiabilidade distribuída** com **velocidade de entrega e baixo custo FinOps**, toda a Software House adota **PostgreSQL + Redis** como backbone distribuído canônico, elevando para brokers ou bancos analíticos dedicados somente mediante novo ADR justificado por métricas reais de escala.

---

## Decisão Arquitetural

### 1. Backbone Distribuído Canônico: PostgreSQL + Redis (*Zero Infra Bloat*)
- **PostgreSQL (Supabase / Gerenciado) como Fonte Única de Verdade (SSoT):**
  - Transações ACID, locks distribuídos relacionais (`SELECT ... FOR UPDATE SKIP LOCKED`), *Transactional Outbox*, busca textual (`tsvector` + GIN), busca vetorial (`pgvector`), dados geoespaciais (`PostGIS`) e particionamento temporal para telemetria.
- **Redis como Camada de Coordenação, Cache e Mensageria Rápida:**
  - Cache compartilhado com chaves prefixadas por `tenant:{tenant_id}:...`, *Rate Limiting* distribuído (*sliding window* / *token bucket*), Pub/Sub e Streams (`CAP-01`, `CAP-06`, `CAP-10`), além de filas assíncronas com retry/DLQ (**BullMQ** em Node/TS ou **ARQ/Celery** em Python).
- **Regra de Restrição:** Introduzir Kafka, RabbitMQ, Elasticsearch ou bancos NoSQL adicionais é **proibido no MVP**, exigindo ADR específico comprovando gargalo real em métricas de produção (`PAT-007`).

### 2. Matriz de Consistência (Forte vs. Eventual)
- **Consistência Forte (PostgreSQL ACID):** Ledger financeiro (`CAP-04`), débito de quotas (`PAT-006`), reserva de estoque/vagas (`CAP-09`), transições críticas de estado (`CAP-08`) e atribuição de atendimento (`CAP-01`).
- **Consistência Eventual (PostgreSQL Outbox → Redis Workers):** Webhooks de saída, cross-sell entre micro-serviços, envio de e-mail/WhatsApp/SMS (`CAP-03`), indexação `pgvector` (`CAP-07`), OCR/mídia (`CAP-05`) e rollups analíticos (`CAP-10`).

### 3. Padrões Obrigatórios de Resiliência em Rede
- **Timeouts Explícitos:** Toda chamada HTTP/RPC externa (LLM, Gateway, ERP, Telecom) define timeout de conexão e leitura (padrão síncrono `≤ 5s`; fluxos lentos vão obrigatoriamente para worker Redis).
- **Retry com Exponential Backoff + Jitter:** Aplicado apenas em falhas transitórias (`429`, `502`, `503`, `504`, timeout de rede) e somente em operações idempotentes, com limite máximo de tentativas e encaminhamento automático para **DLQ** (*Dead Letter Queue*).
- **Circuit Breaker & Bulkhead:** Provedores externos instáveis devem abrir circuito temporariamente (estado persistido/compartilhado no Redis) e isolar pools de workers para impedir que uma integração lenta derrube a API principal.
- **Rate Limiting Distribuído:** Proteção por IP e por `tenant_id` em Redis nas rotas críticas (`auth`, `checkout`, `webhooks`, `ia`, `busca`).

### 4. Rastreabilidade Distribuída (*Distributed Tracing*)
- Toda requisição HTTP, mensagem em `outbox_events` e job Redis (BullMQ/ARQ) propaga obrigatoriamente `X-Correlation-ID` / header W3C `traceparent` e `tenant_id` nos logs JSON estruturados (`PAT-007`), sem exposição de PII.

---

## Consequências
- **Positivas:** Reduz drasticamente complexidade operacional e custo de nuvem (2 peças de infra cobrem SQL, Vetor, Geo, Busca, Cache, Pub/Sub, Filas e Rate Limit), elimina *dual-write* e blinda a latência P95 `< 300ms` nas rotas síncronas.
- **Trade-offs:** Exige disciplina na modelagem de índices PostgreSQL (evitar *table bloat* em `outbox_events` com limpeza periódica), gestão de conexões (connection pooling / PgBouncer) e políticas claras de TTL/eviction no Redis.

---

## Guardrails & Verificação (`@judith`)
- [ ] Nenhum novo broker ou banco externo introduzido sem ADR explícito com justificativa de escala.
- [ ] Todas as chamadas externas possuem timeout explícito, retry limitado com backoff e teste de fallback/DLQ.
- [ ] Chaves de cache/rate-limit no Redis incluem `tenant_id` e TTL obrigatório.
- [ ] `X-Correlation-ID` / `traceparent` propagado da API até o worker assíncrono em testes de integração.

