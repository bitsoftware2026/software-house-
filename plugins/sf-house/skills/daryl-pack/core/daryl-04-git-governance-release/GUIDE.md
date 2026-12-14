---
name: daryl-04-git-governance-release
description: Governança Git (Trunk-Based, Conventional Commits, branch protection, CODEOWNERS RBAC), isolamento de ambientes/segredos, versionamento imutável por SHA e rollback < 2 min para @daryl.
---

# Sub-Skill Core: Git Governance, Secrets & Release (`daryl-04-git-governance-release`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-003` (Zero secrets), `PAT-008` (Golden Pipeline, ambientes & rollback `< 2 min`), `.agents/rules/software-house-rules.md`.
- **Aplica-se a:** 100% dos repositórios e projetos em `projects/`.

## 2. Padrão Canônico de Execução
1. **Fluxo Git & Proteção Estrita de `main`:**
   - **Trunk-Based Development** com branches curtas (`feat/<slug>`, `fix/<slug>`, `chore/<slug>`) e **Conventional Commits** (`feat:`, `fix:`, `refactor:`, `test:`, `ci:`, `docs:`).
   - **Zero Push Direto em `main`:** branch protegida exigindo PR, status checks obrigatórios do Golden Pipeline 100% verdes, resolução de conversas e aprovação da `@judith` (`Score ≥ 9.0`).
2. **Enforce de Território via `.github/CODEOWNERS` & Path Filters:**
   - Refletir o RBAC da Software House: `/frontend/` e `/public/` → `@carol`; `/backend/`, `/prisma/`, `/supabase/` → `@rj`; `/.github/`, `/Dockerfile*`, `/docker-compose*.yml`, `/docs/RUNBOOK.md` → `@daryl`; `/docs/ADR.md`, `/docs/SDD.md` → `@rick`.
3. **Isolamento de Ambientes & Segredos (`PAT-008`):**
   - Três ambientes estritamente separados: `development` (`.env` local ignorado no Git), `preview/staging` (chaves **sandbox** de gateway/APIs e dados sintéticos) e `production` (GitHub Environments protegidos / Secret Manager).
   - Manter `.env.example` 100% sincronizado com as chaves exigidas pelo validador *fail-fast* no boot (Zod/Pydantic), apenas com placeholders seguros.
4. **Artefatos Imutáveis & Rollback em 1 Clique (`< 2 min`):**
   - Toda imagem/build de release recebe tag imutável pelo commit (`sha-<7chars>` + tag semântica `vX.Y.Z`), **proibido** depender apenas de `:latest`.
   - Manter as últimas `N >= 5` imagens prontas no registry; rollback reverte apenas a tag da imagem da aplicação/worker (< 2 min) sem reverter banco destrutivamente graças ao *expand-and-contract* (`PAT-008`).

## 3. Anti-Patterns (NUNCA)
- Permitir merge em `main` com `continue-on-error: true` em steps de teste, typecheck ou SAST.
- Compartilhar chaves de produção (Stripe/Cakto live, banco prod, WhatsApp oficial) em ambientes de preview/PR.
- Versionar `.env`, dumps SQL reais ou certificados `.pfx`/`.pem` no Git.

## 4. Gate Determinístico (`@judith`)
- [ ] `.gitignore` bloqueia `.env*` (exceto `.env.example`), chaves privadas, artefatos de build e `.sh-runs/`.
- [ ] Workflow de deploy referencia imagem por digest ou tag imutável `sha-${GITHUB_SHA::7}` (zero `:latest` solto).
- [ ] Comando exato de rollback em 1 clique documentado e verificável em `docs/RUNBOOK.md`.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Padronizar release imutável e rollback rápido de micro-serviço.
- **Saída:** Step de build publicando `ghcr.io/org/app:sha-${GITHUB_SHA::7}`, deploy atualizando a release ativa por SHA e comando `IMAGE_TAG=sha-<anterior> docker compose up -d --no-deps api worker` documentado em `docs/RUNBOOK.md` (< 60s).

