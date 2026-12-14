---
name: daryl-pack
description: Roteador modular (Progressive Disclosure) dos pacotes técnicos de DevOps, Contêineres, Git/CI-CD, DevSecOps/Deploy www e SRE/Observabilidade do @daryl, separados por Stack Binding (node/ vs. python/, com suporte multi-stack paralelo) + core/. Integrado a ADR-003, ADR-004 (PostgreSQL + Redis) e PAT-006..008.
---

# Skill Roteadora: DevOps, SecOps & SRE Pack (`daryl-pack`)

## 1. Princípio de Stack Binding (Monostack & Multi-Stack) + Zero Context Dilution
**NUNCA** carregue todas as 8 sub-skills de uma só vez sem necessidade.
1. Leia `stack_ref` em `docs/ADR.md`:
   - **Monostack `web/node.yaml`:** carregue apenas `node/*` + os módulos `core/` da task atual (nunca `python/`).
   - **Monostack `web/python.yaml`:** carregue apenas `python/*` + os módulos `core/` da task atual (nunca `node/`).
   - **Multi-Stack (`backend: web/python.yaml` + `frontend: web/node.yaml`):** carregue `python/*` (território `backend/`) e `node/*` (território `frontend/`) como **containers e jobs paralelos isolados por path filter**, mantendo cada runtime 100% puro conforme `.agents/stack/SCHEMA.md`.

---

## 2. Catálogo Oficial de Sub-Skills (`daryl-pack`)

### A. Pacote Puro Node.js / TypeScript (`stack_ref: .agents/stack/web/node.yaml`)
- `node/daryl-01-containers-node/SKILL.md` — Dockerfile multi-stage Node 20 LTS (`USER node` non-root), separação API Next.js vs. BullMQ Worker, `.dockerignore` estrito e *graceful shutdown* (`SIGTERM`).
- `node/daryl-02-cicd-node/SKILL.md` — Golden Pipeline GitHub Actions Node (`< 5 min`): cache npm, `npm run lint`, `tsc --noEmit`, `npm test -- --coverage` (`≥ 95%`), `npm audit`, `prisma migrate deploy` (*expand-and-contract*) e build imutável tag SHA.

### B. Pacote Puro Python / FastAPI (`stack_ref: .agents/stack/web/python.yaml`)
- `python/daryl-01-containers-python/SKILL.md` — Dockerfile multi-stage Python 3.12-slim (`uv`/wheels, `USER appuser` non-root), separação Gunicorn/Uvicorn vs. ARQ/Celery Worker, `.dockerignore` e *graceful shutdown* (`SIGTERM`).
- `python/daryl-02-cicd-python/SKILL.md` — Golden Pipeline GitHub Actions Python (`< 5 min`): cache `uv`/pip, `ruff check .`, `mypy`, `pytest --cov-fail-under=95`, `pip-audit`, `alembic upgrade head` (*expand-and-contract*) e build imutável tag SHA.

### C. Pacotes Core Agnósticos de Runtime (Usados em 100% dos Projetos)
- `core/daryl-03-postgres-redis-ops/SKILL.md` — Backbone canônico `ADR-004`: `docker-compose.yml` com PostgreSQL (`pgvector` + `PostGIS`) + Redis + Workers, PgBouncer/pooling, tuning de TTL/eviction/AOF no Redis e backup diário criptografado + teste de restore.
- `core/daryl-04-git-governance-release/SKILL.md` — Trunk-Based Development, Conventional Commits, proteção de `main`, `CODEOWNERS` alinhado ao RBAC (`@carol`/`@rj`/`@daryl`), ambientes isolados (`dev`/`staging`/`prod`), tags imutáveis SHA e rollback `< 2 min`.
- `core/daryl-05-devsecops-edge-www/SKILL.md` — Semgrep SAST, Gitleaks, Hadolint, Trivy, Reverse Proxy/Edge agnóstico (`Caddy` / `Nginx` / `Cloudflare`), DNS `apex ↔ www`, TLS 1.3 automático, headers (`HSTS`, `CSP`) e smoke check pós-deploy com auto-rollback.
- `core/daryl-06-observability-sre-runbook/SKILL.md` — OpenTelemetry (`traceparent`), logs JSON estruturados sem PII, Sentry com scrubbing, `/health` + `/ready` (DB + Redis), SLIs/SLOs (`PAT-007`), alertas de 5xx/webhook/Outbox/DLQ/quota e `docs/RUNBOOK.md`.

---

## 3. Atalho de Carga por Tipo de Task (`docs/TASK-PR.md`)

| Tipo de Task no `TASK-PR.md` | Sub-skills Carregadas (`<stack>` = `node`, `python` ou ambos em multi-stack) | Referência `knowledge/` |
|---|---|---|
| **Dockerfiles & Compose Local/Prod** | `<stack>/daryl-01-*` + `core/daryl-03-*` | `ADR-004`, `PAT-008` |
| **Golden Pipeline CI/CD & Git Protection** | `<stack>/daryl-02-*` + `core/daryl-04-*` + `core/daryl-05-*` | `ADR-003`, `PAT-008` |
| **Deploy Produção, DNS/TLS `www` & Edge** | `core/daryl-04-*` + `core/daryl-05-*` + `core/daryl-06-*` | `ADR-003`, `ADR-004`, `PAT-007/008` |
| **Observabilidade, SLOs, Backups & Runbook** | `core/daryl-03-*` + `core/daryl-06-*` | `ADR-004`, `PAT-006`, `PAT-007`, `PAT-008` |

---

## 4. Guardrails ACID & Auditoria (`@rick` & `@judith`)
- **Imutabilidade & Segurança:** Nenhum container roda como `root`, nenhuma imagem sobe com `:latest` isolado e nenhum merge ocorre em `main` sem pipeline verde (`< 5 min`), SAST/Secret Scan limpos e cobertura `≥ 95%`.
- **Evidência:** `@daryl` registra em `.context.md` quais sub-skills `daryl-*` foram aplicadas, os outputs de validação e entrega `docs/RUNBOOK.md` aderente ao `validate-handoff.mjs`.

