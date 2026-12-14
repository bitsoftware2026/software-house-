---
name: ms-discovery-growth
description: Skill de utilidade para Discovery, Smoke Test Factory, Unit Economics (CAC/LTV/Churn), Order Bump/Upsell e Retenção de Micro-SaaS. Mapeia PAT-004, PAT-009 e ADR-002 para @morgan e @rosita.
---

# Skill: Microservices Discovery, Smoke Test & Growth (`ms-discovery-growth`)

## 1. Quando Acionar (Roteamento Papel → Skill)
- **Responsáveis (`R`):** `@morgan` (Fase 1: `PRD.md`, `GROWTH.md`) e `@rosita` (Fase 2: `EPICO.md`, `BACKLOG.md`, `ACCEPTANCE-CRITERIA.md`).
- **Consultados (`C`):** `@rick` (viabilidade técnica e grau de complexidade P/M/G).

## 2. Base de Conhecimento Carregada Sob Demanda
1. `knowledge/patterns/PAT-004-esteira-smoke-test-para-mvp-factory.md` — Telemetria de Smoke Test, gates Go/No-Go e extração `npm run extract`.
2. `knowledge/patterns/PAT-009-retencao-onboarding-e-lifecycle.md` — Marcos de ativação (*Time-to-Value* < 10 min), upsell in-app por quota e *cancelation deflection*.
3. `knowledge/architecture/ADR-002-monorepo-financas-slo.md` — Referência de funil SLO e reuso em monorepo.

## 3. Fluxo Lógico (Papel → Skill → Entregável)
1. **Validar Tese & ICP:** Ler `docs/PITCH.md` e definir North Star Metric + Unit Economics (CAC, LTV, Payback, Churn, NRR).
2. **Estruturar Monetização em 3 Camadas:** Core + até 2 Order Bumps (20%–35% do core) + 1 Upsell 1-clique (priorizando cross-sell da própria vertical).
3. **Aplicar Gate Binário de Smoke Test:** Exigir metas mínimas (`LP→Checkout ≥ 8%`, `Core ≥ 25%`, `Bump ≥ 15%`, `Upsell ≥ 12%`) antes de promover para MVP com backend.
4. **Instrumentar Lifecycle:** Definir os 4 eventos `lifecycle.*` (`account_created`, `first_setup_completed`, `aha_moment_reached`, `habit_formed`) já no escopo do MVP.

## 4. Guardrails ACID
- **Atomicidade:** Não emitir `GROWTH.md` sem North Star Metric e Unit Economics; não emitir `BACKLOG.md` sem `ACCEPTANCE-CRITERIA.md` em Gherkin binário.
- **Consistência:** Zero dados de cartão ou secrets de gateway no modo `smoke_test`.

