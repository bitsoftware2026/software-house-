---
name: rj-pack
description: Roteador modular (Progressive Disclosure) dos pacotes técnicos de engenharia backend do @rj, separados por Stack Binding puro (node/ vs. python/) + protocolos core/. Integrado a ADR-003, ADR-004 (PostgreSQL + Redis), CAP-01..10 e PAT-001..008.
---

# Skill Roteadora: Backend Engineering Pack (`rj-pack`)

## 1. Princípio de Pureza de Stack & Zero Context Dilution (`@marco` + `@rick`)
**NUNCA** carregue todas as 11 sub-skills nem misture sub-skills de `node/` com `python/` na mesma tarefa.
1. Leia o `stack_ref` de `docs/ADR.md` (ou da camada `backend` em projetos multi-stack).
2. Carregue **apenas** os módulos correspondentes à stack travada (`node/` **OU** `python/`) + os módulos `core/` exigidos pela task atual de `docs/TASK-PR.md`.

---

## 2. Matriz de Roteamento por `stack_ref` e Tipo de Tarefa

### A. Pacote Puro Node.js / TypeScript (`stack_ref: .agents/stack/web/node.yaml`)
- `node/rj-01-typing-contracts-node/SKILL.md` — TypeScript 5 strict (zero `any`), Zod (`.strict()`), env *fail-fast* e geração de tipos OpenAPI.
- `node/rj-02-postgres-orms-node/SKILL.md` — PostgreSQL `snake_case`, Prisma ORM + Migrate (*expand-and-contract*), `BigInt`/`Decimal`, `FOR UPDATE SKIP LOCKED`, `pgvector`/`PostGIS`.
- `node/rj-06-redis-messaging-node/SKILL.md` — Redis `tenant:{tenant_id}:...` com TTL, Rate Limit, Outbox → Redis Streams & **BullMQ** (SLA timers, retries+jitter, DLQ).
- `node/rj-07-clean-arch-testing-node/SKILL.md` — Clean Architecture (`PAT-001`), FSM (`CAP-08`), Vitest/Jest + Testcontainers + `fast-check`, cobertura `≥ 95%`.

### B. Pacote Puro Python / FastAPI (`stack_ref: .agents/stack/web/python.yaml`)
- `python/rj-01-typing-contracts-python/SKILL.md` — Python 3.12+ strict type hints (`Annotated`/`Protocol`), Pydantic v2 (`extra="forbid"`), `pydantic-settings` *fail-fast*, Ruff + Mypy strict.
- `python/rj-02-postgres-orms-python/SKILL.md` — PostgreSQL `snake_case`, SQLAlchemy 2.0 Async (`asyncpg`) + Alembic (*expand-and-contract*), `Decimal`/`BigInteger`, `with_for_update(skip_locked=True)`, `pgvector`/`PostGIS`.
- `python/rj-06-redis-messaging-python/SKILL.md` — Redis `tenant:{tenant_id}:...` com TTL, Rate Limit, Outbox → Redis Streams & **ARQ / Celery** (SLA timers, retries+jitter, DLQ).
- `python/rj-07-clean-arch-testing-python/SKILL.md` — Clean Architecture (`PAT-001`), FastAPI DI, FSM (`CAP-08`), Pytest + `pytest-cov` + Testcontainers + `Hypothesis`, cobertura `≥ 95%`.

### C. Pacotes Core Agnósticos de Runtime (Usados em Node e Python)
- `core/rj-03-api-design-openapi/SKILL.md` — Contract-First OpenAPI 3.0 (`docs/SDD.md`), RFC 9457 Problem Details, paginação cursor, `Idempotency-Key`, `X-Correlation-ID`/`traceparent`.
- `core/rj-04-integrations-webhooks/SKILL.md` — `PaymentGatewayAdapter` (`ADR-003`), webhooks HMAC-SHA256 + anti-replay (`UNIQUE(provider, event_id)`), timeouts, retries+jitter e circuit breaker (`ADR-004`).
- `core/rj-05-appsec-auth-multitenancy/SKILL.md` — JWT `≤ 15m` + Refresh HttpOnly, RBAC/Entitlements (`PAT-005`), `tenant_id` do token + PostgreSQL RLS, AES-256-GCM e OWASP API Top 10.

---

## 3. Atalho de Carga por Tipo de Task (`docs/TASK-PR.md`)

| Tipo de Task no `TASK-PR.md` | Sub-skills Carregadas (substitua `<stack>` por `node` ou `python`) | Referência `knowledge/` |
|---|---|---|
| **Migração / Modelagem DB** | `<stack>/rj-01-*` + `<stack>/rj-02-*` | `ADR-004`, `CAP-04/06/07/09/10`, `PAT-008` |
| **Novo Endpoint REST / CRUD** | `<stack>/rj-01-*` + `core/rj-03-*` + `core/rj-05-*` | `ADR-003`, `PAT-003`, `PAT-005` |
| **Checkout / Webhook / Cross-Sell** | `<stack>/rj-01-*` + `core/rj-04-*` + `<stack>/rj-06-*` | `ADR-003`, `ADR-004`, `CAP-04/06`, `PAT-003` |
| **Workers / Filas / RAG / SLA / Cache** | `<stack>/rj-02-*` + `<stack>/rj-06-*` + `core/rj-05-*` | `ADR-004`, `CAP-01..10`, `PAT-006` |
| **Refatoração / Suíte de Testes `≥ 95%`** | `<stack>/rj-07-*` + `core/rj-05-*` | `PAT-001`, `PAT-003`, `PAT-005` |

---

## 4. Guardrails ACID & Auditoria (`@rick` & `@judith`)
- **Pureza:** Se o PR misturar ORM/validador fora do `stack_ref` declarado no `docs/ADR.md`, `@judith` emite `NEEDS_REFINEMENT`.
- **Evidência:** Toda entrega do `@rj` deve registrar em `.context.md` quais sub-skills `rj-*` foram aplicadas e os resultados reais de lint, typecheck, testes (`≥ 95%`) e testes negativos de segurança.

