---
name: daryl-02-cicd-node
description: Golden Pipeline GitHub Actions (< 5 min) para Node.js / TypeScript (lint, tsc --noEmit, Vitest/Jest coverage >= 95%, npm audit, Prisma migrate expand-and-contract e build SHA) para web/node.yaml (@daryl).
---

# Sub-Skill Node: Golden Pipeline CI/CD (`daryl-02-cicd-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (`quality_and_ci_gates`: `npm run lint`, `npx tsc --noEmit`, `npm test -- --coverage`, `coverage_min: 95`, `npm run build`, `semgrep`).
- **Herda:** `PAT-008` (Golden Pipeline `< 5 min` & *expand-and-contract*), `ADR-003`, `ADR-004`.

## 2. Padrão Canônico de Execução
1. **Jobs Paralelos & Cache Determinístico (`< 5 min`):**
   - `actions/setup-node@v4` com `node-version: '20'` e `cache: 'npm'`.
   - Em projetos **multi-stack** ou monorepo (`PAT-002`), aplicar `paths` / `dorny/paths-filter` (ex.: `frontend/**`) para rodar apenas quando arquivos do território Node mudarem.
2. **Sequência Exata dos Gates Obrigatórios (Espelhando `web/node.yaml`):**
   1. `npm ci` (lockfile imutável);
   2. `npx prisma validate && npx prisma generate` (quando backend Node);
   3. `npm run lint` + `npx tsc --noEmit` (paralelizáveis);
   4. **Serviços efêmeros de CI (`services:`):** `postgres` (`pgvector`) + `redis` com healthchecks para testes reais de integração;
   5. `npm test -- --coverage` exigindo **cobertura `≥ 95%`** (falha automática se `< 95%`);
   6. `npm audit --audit-level=high` + `Semgrep` + `Gitleaks` (`core/daryl-05`);
   7. `npm run build` + build/push de imagem Docker com tag `sha-${GITHUB_SHA::7}`.
3. **Migração Prisma Zero-Downtime no Deploy (`PAT-008`):**
   - Em `staging` e `production`, rodar `npx prisma migrate deploy` em job pré-rollout **apenas** com migrações *expand-and-contract* (compatíveis com a release `N-1`), nunca `prisma db push` nem `migrate reset`.

## 3. Anti-Patterns (NUNCA)
- Omitir serviços `postgres`/`redis` no CI mockando toda a camada de persistência.
- Usar `prisma migrate dev` ou `prisma db push` em pipelines de staging/produção.
- Marcar qualquer check de lint, typecheck ou cobertura com `continue-on-error: true`.

## 4. Gate Determinístico (`@judith`)
- [ ] `.github/workflows/ci-cd.yml` executa todos os comandos de `quality_and_ci_gates` do `web/node.yaml` em `< 5 min`.
- [ ] Threshold de cobertura `≥ 95%` bloqueia o job automaticamente se não atingido.
- [ ] Deploy em `main` só inicia se `lint`, `typecheck`, `test`, `sast` e `build` terminarem `success`.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Pipeline CI/CD para Micro-SaaS monostack `web/node.yaml`.
- **Saída:** Workflow GitHub Actions com `concurrency` cancelando runs obsoletos de PR, `services: { postgres, redis }`, gates `lint` + `tsc --noEmit` + `vitest run --coverage` (`>= 95%`) + `semgrep` + `gitleaks`, preview em PR e deploy por tag `sha-${GITHUB_SHA::7}` em `main`.

