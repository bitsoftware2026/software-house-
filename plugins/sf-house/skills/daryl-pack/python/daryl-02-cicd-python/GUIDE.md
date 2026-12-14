---
name: daryl-02-cicd-python
description: Golden Pipeline GitHub Actions (< 5 min) para Python 3.12+ / FastAPI (ruff check, mypy, pytest --cov-fail-under=95, pip-audit, Alembic expand-and-contract e docker build --target production) para web/python.yaml (@daryl).
---

# Sub-Skill Python: Golden Pipeline CI/CD (`daryl-02-cicd-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (`quality_and_ci_gates`: `ruff check .`, `mypy src/ backend/`, `pytest --cov=backend --cov-fail-under=95`, `docker build --target production .`, `semgrep`).
- **Herda:** `PAT-008` (Golden Pipeline `< 5 min` & *expand-and-contract*), `ADR-003`, `ADR-004`.

## 2. Padrão Canônico de Execução
1. **Setup Rápido & Isolamento Multi-Stack (`< 5 min`):**
   - `actions/setup-python@v5` com `python-version: '3.12'` + cache determinístico (`uv` ou `pip`).
   - Em projetos **multi-stack** (ex.: `backend: web/python.yaml` + `frontend: web/node.yaml`), rodar este job em paralelo com `node/daryl-02-cicd-node`, filtrado por `backend/**` em PRs e validando o contrato `OpenAPI 3.0` compartilhado.
2. **Sequência Exata dos Gates Obrigatórios (Espelhando `web/python.yaml`):**
   1. Instalação congelada de dependências (`uv sync --frozen` / `pip install -r requirements-dev.txt`);
   2. `ruff check .` + `ruff format --check .` + `mypy src/ backend/`;
   3. **Serviços efêmeros de CI (`services:`):** `pgvector/pgvector:pg16` (ou PostGIS quando aplicável) + `redis:7-alpine` com healthchecks;
   4. `alembic upgrade head` validando migrações limpas do zero no banco de CI;
   5. `pytest --cov=backend --cov-fail-under=95` (zero testes `skipped` para mascarar falhas);
   6. `pip-audit` + `Semgrep` + `Gitleaks` (`core/daryl-05`);
   7. `docker build --target production .` e publicação imutável `sha-${GITHUB_SHA::7}`.
3. **Migração Alembic Zero-Downtime no Deploy (`PAT-008`):**
   - Rodar `alembic upgrade head` como step atômico pré-rollout das novas réplicas, garantindo compatibilidade *expand-and-contract* com a versão em execução para preservar rollback imediato.

## 3. Anti-Patterns (NUNCA)
- Substituir PostgreSQL + Redis por SQLite/mocks em memória na etapa de CI (esconde erros reais de `asyncpg`, `pgvector`, `PostGIS` e locks `FOR UPDATE`).
- Permitir `--cov-fail-under` abaixo de `95` ou ignorar erros do `mypy`/`ruff`.
- Subir container novo antes de validar `alembic upgrade head` (fase *expand*).

## 4. Gate Determinístico (`@judith`)
- [ ] `.github/workflows/ci-cd.yml` executa fielmente os gates de `web/python.yaml` em `< 5 min`.
- [ ] Serviços `postgres` e `redis` reais sobem no GitHub Actions antes do `pytest`.
- [ ] Merge em `main` bloqueado se cobertura `< 95%`, falha de tipo, lint, SAST ou build Docker.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Pipeline CI/CD multi-stack (`backend: web/python.yaml`, `frontend: web/node.yaml`).
- **Saída:** `.github/workflows/ci-cd.yml` com 3 jobs paralelos (`ci-backend-python`, `ci-frontend-node`, `secops-sast-secrets`) convergindo no gate `release-and-deploy` que publica tags `sha-${GITHUB_SHA::7}` e valida `/ready` em produção.

