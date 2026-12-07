---
name: daryl-01-containers-python
description: Dockerfiles multi-stage seguros para Python 3.12+ / FastAPI / Uvicorn / ARQ-Celery (non-root USER appuser, uv/wheels enxutos, .dockerignore estrito, healthchecks e graceful shutdown SIGTERM) para web/python.yaml (@daryl).
---

# Sub-Skill Python: Containers & Runtime (`daryl-01-containers-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (Python 3.12+, FastAPI, Uvicorn, SQLAlchemy Async, ARQ/Celery).
- **Herda:** `ADR-003` (Zero secrets na imagem), `ADR-004` (Workers isolados), `PAT-008` (Multi-stage non-root).
- **Regra de Pureza:** Aplicar exclusivamente a territórios com `stack_ref: web/python.yaml` (monostack ou camada `backend` em multi-stack).

## 2. Padrão Canônico de Execução
1. **Dockerfile Multi-Stage Enxuto (`builder` → `production`):**
   - Pinar imagem base explícita `python:3.12-slim-bookworm` (nunca `python:latest`).
   - Stage `builder`: instala compiladores temporários (`build-essential` apenas se necessário) e constrói virtualenv/wheels determinísticos (`uv sync --frozen --no-dev` ou `pip wheel --no-cache-dir --require-hashes`).
   - Stage `production` (`--target production`, conforme `web/python.yaml`): copia apenas o `.venv` pronto e o código da aplicação — **zero `gcc`, zero cache pip/uv e zero pacotes de teste/dev**.
   - Definir `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"`.
2. **Execução `non-root` & Higiene de Build:**
   - Criar usuário dedicado sem shell (`groupadd -r appgroup && useradd -r -g appgroup -u 10001 appuser`) e declarar `USER appuser` antes do `CMD`.
   - `.dockerignore` obrigatório bloqueando `.venv`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`, `.git`, `.env*`, `tests`, `docs`.
3. **Separação ASGI API vs. Worker ARQ/Celery & *Graceful Shutdown*:**
   - API roda `uvicorn` (ou `gunicorn -k uvicorn.workers.UvicornWorker` com `--timeout-graceful-shutdown 25`) na forma exec `["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]`.
   - Workers assíncronos (`arq backend.worker.WorkerSettings` ou `celery -A ... worker`) rodam em **container isolado** reutilizando a mesma imagem `production`, drenando tarefas em voo ao receber `SIGTERM`.

## 3. Anti-Patterns (NUNCA)
- Rodar `uvicorn` com `--reload` em imagem de produção ou executar container como `root`.
- Deixar `build-essential`/`gcc` no stage final `production` (aumenta superfície de ataque e CVEs no Trivy).
- Usar `pip install -r requirements.txt` sem lockfile/versões pinadas.

## 4. Gate Determinístico (`@judith`)
- [ ] `docker build --target production .` (comando oficial do `web/python.yaml`) conclui com sucesso e `USER appuser` ativo.
- [ ] `hadolint Dockerfile` e `trivy image` sem vulnerabilidades críticas não mitigadas.
- [ ] `.dockerignore` bloqueia `.env*`, `.venv`, `__pycache__` e `.git`.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Containerizar API FastAPI + Worker ARQ em Python 3.12.
- **Saída:** `Dockerfile` multi-stage com `--target production`, `python:3.12-slim-bookworm`, `uv sync --frozen --no-dev`, `USER appuser`, `HEALTHCHECK` em `/health`, serviço `api` (`uvicorn`) e serviço `worker` (`arq`) isolados no `docker-compose.yml`.

