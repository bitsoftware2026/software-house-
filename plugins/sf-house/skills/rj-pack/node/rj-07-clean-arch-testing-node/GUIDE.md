---
name: rj-07-clean-arch-testing-node
description: Clean Architecture/Hexagonal (PAT-001) em TypeScript, FSM determinística e suíte de testes >= 95% com Vitest/Jest, Testcontainers (PostgreSQL + Redis) e fast-check para web/node.yaml (@rj).
---

# Sub-Skill Node: Clean Architecture & Testing (`rj-07-clean-arch-testing-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (TypeScript strict, Vitest/Jest, `coverage_min: 95`).
- **Herda:** `PAT-001` (Clean Architecture), `PAT-003`, `PAT-005`, `CAP-04` (testes de borda financeira), `CAP-08` (FSM).

## 2. Padrão Canônico de Execução
1. **Estrutura Hexagonal / Clean Architecture (`backend/src/`):**
   - `domain/` — Entidades, Value Objects (`Cents`, `TenantId`), máquinas de estado (FSM) e regras puras (**zero dependência** de Prisma, Redis ou Next.js).
   - `application/` — Casos de uso e interfaces (*Ports*: `PaymentGatewayPort`, `OrderRepository`, `EventPublisher`).
   - `infrastructure/` — Adaptadores concretos (Prisma repositories, Redis/BullMQ adapters, gateways Stripe/Cakto).
   - `interfaces/` — Route Handlers HTTP, middlewares de auth/rate-limit e mapeadores Zod → Caso de Uso → RFC 9457.
2. **Pirâmide de Testes Determinística (`≥ 95%` cobertura):**
   - **Unitários (Domínio/Application):** rápidos, sem I/O, padrão AAA (*Arrange-Act-Assert*), cobrindo 100% das transições válidas/inválidas de FSM (`CAP-08`) e regras de negócio.
   - **Property-Based (`fast-check`):** obrigatório em `CAP-04` para provar invariantes monetárias (soma de parcelas ímpares em centavos = total exato, zero erro de arredondamento).
   - **Integração (PostgreSQL + Redis reais via Testcontainers ou banco de teste isolado):** valida migrações, constraints `UNIQUE`/`CHECK`, `FOR UPDATE SKIP LOCKED`, `pgvector`, webhooks e filas BullMQ.
3. **Cenários Negativos Obrigatórios em Todo PR:**
   - Anti-BOLA/IDOR (Tenant A tentando ler/alterar recurso do Tenant B → `403`/`404`).
   - Anti-Tampering de preço e Mass Assignment (`422` ao enviar campos proibidos).
   - Concorrência (2 requisições simultâneas no último item de estoque / mesma etapa de aprovação → 1 sucesso + 1 `409`).
   - Zero PII real em fixtures (usar exclusivamente dados sintéticos determinísticos).

## 3. Anti-Patterns (NUNCA)
- Importar `PrismaClient` ou `ioredis` dentro de `domain/`.
- Usar `.skip` / `.only` ou mockar SQL inteiro para esconder bugs de query/concorrência.
- Submeter PR com cobertura `< 95%` ou sem testes de isolamento multi-tenant.

## 4. Gate Determinístico (`@judith`)
- [ ] `npm test -- --coverage` atinge `≥ 95%` em statements/branches/functions/lines sem testes pulados.
- [ ] `domain/` não importa módulos de `infrastructure/` ou `interfaces/`.
- [ ] Testes negativos de segurança (IDOR, HMAC inválido, replay, concorrência) passam no CI.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Caso de uso de split financeiro com 3 parcelas (`CAP-04`).
- **Saída:** Função pura `splitCents(totalCents: bigint, parts: number): bigint[]` em `domain/finance/split.ts` + teste `fast-check` provando `sum(splitCents(n, k)) === n` para todo `n >= 0` e `k >= 1`, mais teste de integração validando idempotência no PostgreSQL.

