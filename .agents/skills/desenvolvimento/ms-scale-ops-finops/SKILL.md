---
name: ms-scale-ops-finops
description: Skill de utilidade para produção em escala e sistemas distribuídos (PostgreSQL + Redis): Resiliência Distribuída (ADR-004), FinOps de IA/Quotas/Filas (PAT-006), Observabilidade/SLOs (PAT-007) e Golden Pipeline CI/CD & Rollback (PAT-008). Consumida por @rick, @rj, @daryl e @judith.
---

# Skill: Microservices Scale Ops, FinOps & Golden Pipeline (`ms-scale-ops-finops`)

## 1. Quando Acionar (Roteamento Papel → Skill)
- **Responsáveis (`R`):** `@daryl` (CI/CD, Docker, PostgreSQL/Redis ops, Sentry, `/health`, `/ready`, `RUNBOOK.md`) e `@rj` (resiliência distribuída `ADR-004`, quotas atômicas, filas Redis, logs JSON sanitizados).
- **Aprovador (`A`):** `@judith` (auditoria pré-produção e Score ≥ 9.0).

## 2. Base de Conhecimento Carregada Sob Demanda
1. `knowledge/architecture/ADR-004-resiliencia-sistemas-distribuidos.md` — Backbone **PostgreSQL + Redis**, timeouts explícitos, retries com backoff+jitter, circuit breaker, rate limit distribuído e `traceparent`.
2. `knowledge/patterns/PAT-006-finops-ia-quotas-e-filas-assincronas.md` — Ledger de créditos com débito atômico, hard caps de IA/telecom, cache e DLQ.
3. `knowledge/patterns/PAT-007-observabilidade-slos-e-alertas.md` — Logs JSON com `X-Correlation-ID`, `/health`, `/ready`, SLOs e redator de PII.
4. `knowledge/patterns/PAT-008-ci-cd-golden-pipeline-e-rollback.md` — Golden Pipeline (< 5 min), Docker non-root, migrações *expand-and-contract* e rollback em 1 clique.

## 3. Fluxo Lógico (Papel → Skill → Entregável)
1. **Blindar Resiliência Distribuída (`ADR-004`):** Garantir backbone PostgreSQL + Redis (sem brokers extras no MVP), timeouts explícitos, circuit breaker, rate limiting no Redis e DLQ monitorada.
2. **Blindar Entrega (CI/CD):** Pipeline obrigatório (`lint → typecheck → test ≥ 95% → Semgrep SAST → build → preview`) bloqueando merge em `main` em qualquer falha.
3. **Instrumentar Observabilidade:** Expor `/health` e `/ready` (validando PostgreSQL + Redis), propagar `X-Correlation-ID` / `traceparent` e sanitizar segredos/PII nos logs e no Sentry.

## 4. Guardrails ACID
- **Atomicidade:** Migrações de banco seguem *expand-and-contract* para que rollback de container nunca quebre o schema.
- **Durabilidade:** Backup diário criptografado do PostgreSQL + política de TTL/persistência do Redis e teste de restore periódico documentados em `docs/RUNBOOK.md`.

