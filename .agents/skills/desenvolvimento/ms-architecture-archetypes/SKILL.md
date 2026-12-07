---
name: ms-architecture-archetypes
description: Skill de utilidade para seleção híbrida 80/20 de arquétipos técnicos e sistemas distribuídos (ADR-004, CAP-01..10 sobre PostgreSQL + Redis), perfis de compliance por vertical, Clean Architecture (PAT-001) e Monorepo (PAT-002).
---

# Skill: Microservices Architecture Archetypes & Verticals (`ms-architecture-archetypes`)

## 1. Quando Acionar (Roteamento Papel → Skill)
- **Responsável (`R`):** `@rick` (Fase 3: `docs/ADR.md`, `docs/SDD.md`).
- **Consumidores (`C`/`I`):** `@rj` (backend), `@carol` (frontend), `@daryl` (infra/Redis/PostgreSQL), `@judith` (auditoria SDD).

## 2. Base de Conhecimento Carregada Sob Demanda (Regra 80/20)
- **Fundação Distribuída Global (`knowledge/architecture/`):**
  - `ADR-004-resiliencia-sistemas-distribuidos.md` — Backbone canônico **PostgreSQL + Redis** (*zero infra bloat*), consistência forte vs. eventual, timeouts, retries com backoff+jitter, circuit breaker, rate limit distribuído e `traceparent`.
- **80% Capacidade Técnica (`knowledge/architecture/capabilities/`):**
  - `CAP-01-realtime-omnichannel.md` — WebSockets por tenant, Redis Pub/Sub, filas sem dupla atribuição.
  - `CAP-02-voice-audio-ai.md` — Voz ao vivo (< 500ms) vs. áudio assíncrono via Presigned URL, storage privado.
  - `CAP-03-messaging-triggers.md` — Filas + scheduler idempotente, throttling por canal e opt-out universal.
  - `CAP-04-ledger-financial.md` — Zero `float` (`BIGINT`/`DECIMAL`), ledger *append-only*, `Idempotency-Key`.
  - `CAP-05-document-media-async.md` — Upload direto em quarentena, *magic bytes*, workers isolados de OCR/mídia.
  - `CAP-06-event-driven-outbox-saga.md` — *Transactional Outbox* no PostgreSQL, Relay Worker → Redis Streams/BullMQ/ARQ, consumidores idempotentes, Saga compensatória e DLQ.
  - `CAP-07-rag-vector-agent-orchestration.md` — RAG multi-tenant em PostgreSQL `pgvector` + FTS, ingestão assíncrona Redis, cache semântico e *citation grounding*.
  - `CAP-08-workflow-state-machine-bpm.md` — FSM determinística com lock otimista, `workflow_transitions` imutável e timers de SLA no Redis.
  - `CAP-09-catalog-inventory-geo-search.md` — CQRS leve com cache Redis, reserva atômica `FOR UPDATE` (*zero overselling*), FTS (`tsvector`) e `PostGIS`.
  - `CAP-10-analytics-cdc-olap-telemetry.md` — Ingestão via Redis Streams, PostgreSQL particionado + *Materialized Views* (isolando OLAP de OLTP) e exportação assíncrona.
- **20% Compliance de Vertical (`knowledge/architecture/verticals/` — 13 Perfis):**
  - `VERT-comtech.md` | `VERT-fintech.md` *(alias `financas`)* | `VERT-saude.md` *(alias `healttech`)*
  - `VERT-legaltech.md` | `VERT-accountech.md` | `VERT-edutech.md` | `VERT-martech.md` | `VERT-criatech.md`
  - `VERT-customer.md` | `VERT-retailtech.md` | `VERT-logtech.md` | `VERT-autotech.md` | `VERT-govtech.md`
- **Fundação Estrutural:** `PAT-001-secomp2026-clean-architecture.md` e `PAT-002-monorepo-financas-slo.md`.

## 3. Fluxo Lógico (Papel → Skill → Entregável)
1. **Classificar o Micro-Serviço:** Identificar 1 Vertical (`VERT-*`) + 1 a 3 Capacidades (`CAP-01..10`) sempre ancoradas no backbone **PostgreSQL + Redis** (`ADR-004`).
2. **Declarar Herança no `docs/ADR.md`:** Citar explicitamente `ADR-003`, `ADR-004`, `CAP-*` e `VERT-*` herdados em vez de reescrever decisões já homologadas.
3. **Gerar `docs/SDD.md` (SSoT):** Emitir schemas relacionais PostgreSQL em `snake_case` (incluindo `outbox_events`, `pgvector`/`PostGIS` quando aplicável), chaves/filas Redis por `tenant_id`, contratos Zod/Pydantic (`.strict()` / `extra="forbid"`) e rotas OpenAPI 3.0.

## 4. Guardrails ACID
- **Atomicidade:** `docs/ADR.md` e `docs/SDD.md` devem ser entregues juntos e sincronizados antes do handoff para `@judith`.
- **Isolamento:** Cada micro-serviço mantém seu próprio banco/schema PostgreSQL isolado e prefixo de namespace no Redis (`tenant:{tenant_id}:...`).

