---
name: rj-07-clean-arch-testing-python
description: Clean Architecture/Hexagonal (PAT-001) em Python/FastAPI, FSM determinística e suíte de testes >= 95% com Pytest, pytest-asyncio, Testcontainers (PostgreSQL + Redis) e Hypothesis para web/python.yaml (@rj).
---

# Sub-Skill Python: Clean Architecture & Testing (`rj-07-clean-arch-testing-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (Python 3.12+, FastAPI, `pytest --cov=backend --cov-fail-under=95`).
- **Herda:** `PAT-001` (Clean Architecture), `PAT-003`, `PAT-005`, `CAP-04` (testes de borda financeira), `CAP-08` (FSM).

## 2. Padrão Canônico de Execução
1. **Estrutura Hexagonal / Clean Architecture (`backend/`):**
   - `domain/` — Entidades, Value Objects (`Decimal`/centavos, `TenantId`), máquinas de estado (FSM) e regras puras (**zero import** de FastAPI, SQLAlchemy ou Redis).
   - `application/` — Casos de uso e `Protocol`s (*Ports*: `PaymentGatewayPort`, `OrderRepository`, `OutboxWriter`).
   - `infrastructure/` — Adaptadores concretos (repositórios SQLAlchemy Async, Redis/ARQ adapters, gateways Stripe/Cakto).
   - `interfaces/` — Routers FastAPI, dependências `Depends(...)`, middlewares de `X-Correlation-ID`/auth e handlers RFC 9457.
2. **Pirâmide de Testes Determinística (`≥ 95%` cobertura):**
   - **Unitários (Domínio/Application):** rápidos, padrão AAA (*Arrange-Act-Assert*), cobrindo 100% das transições válidas/proibidas da FSM (`CAP-08`) e regras de domínio.
   - **Property-Based (`Hypothesis`):** obrigatório em `CAP-04` para provar invariantes monetárias (ex.: parcelamento em `Decimal`/centavos sem perda de 1 centavo para qualquer entrada).
   - **Integração (`pytest-asyncio` + `httpx.AsyncClient(transport=ASGITransport(app))` + Testcontainers PostgreSQL/Redis):** valida migrações Alembic, constraints `CHECK`/`UNIQUE`, `with_for_update(skip_locked=True)`, `pgvector`, webhooks e workers ARQ.
3. **Cenários Negativos Obrigatórios em Todo PR:**
   - Anti-BOLA/IDOR (Tenant A tentando ler/alterar recurso ou chunk `pgvector` do Tenant B → `403`/`404`).
   - Anti-Tampering de preço e Mass Assignment (`422` ao enviar campo extra proibido pelo Pydantic).
   - Concorrência (`asyncio.gather` com 2 requisições simultâneas no último estoque ou mesma transição de FSM → 1 sucesso + 1 `409`).
   - Zero PII real em fixtures (usar fábricas sintéticas determinísticas).

## 3. Anti-Patterns (NUNCA)
- Importar `sqlalchemy`, `fastapi` ou `redis` dentro de `domain/`.
- Usar `@pytest.mark.skip` para esconder falhas ou trocar PostgreSQL por SQLite em testes de `pgvector`/`PostGIS`/`FOR UPDATE` (SQLite mascara bugs reais de concorrência e SQL).
- Submeter PR com cobertura `< 95%` ou sem testes negativos multi-tenant.

## 4. Gate Determinístico (`@judith`)
- [ ] `pytest --cov=backend --cov-fail-under=95` passa 100% sem testes pulados (`skipped = 0`).
- [ ] `domain/` mantém 0 acoplamentos com `infrastructure/` ou `interfaces/`.
- [ ] Testes negativos de segurança (IDOR, HMAC inválido, replay, concorrência) passam contra PostgreSQL + Redis reais.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Função de parcelamento exato em centavos (`CAP-04`) + teste concorrente de estoque (`CAP-09`).
- **Saída:** `split_cents(total: int, parts: int) -> list[int]` em `domain/finance/split.py` validada com `@given(st.integers(min_value=0, max_value=10_000_000), st.integers(min_value=1, max_value=48))` provando `sum(result) == total`, mais teste `asyncio.gather` contra PostgreSQL comprovando 0 *overselling*.

