---
name: carol-06-testing-apptest-python
description: Suíte de testes automatizados >= 95% para Web Python/Streamlit com streamlit.testing.v1.AppTest, pytest-cov, respx (mocks HTTP RFC 9457) e testes negativos de isolamento de cache/sessão entre tenants para web/python.yaml (@carol).
---

# Sub-Skill Python: Streamlit AppTest & Security Testing (`carol-06-testing-apptest-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (`pytest --cov=frontend --cov-fail-under=95`, `ruff`, `mypy`).
- **Herda:** `ADR-003`, `PAT-003`, `PAT-005`, `docs/ACCEPTANCE-CRITERIA.md` (BDD `@rosita`), `core/carol-05`.

## 2. Padrão Canônico de Execução
1. **Pirâmide de Testes Determinística (`≥ 95%` cobertura):**
   - **Unitários (Sistema Abstrato & Fechado):** testam schemas Pydantic `extra="forbid"`, formatadores de moeda/centavos e mapeadores RFC 9457 em `frontend/domain/` e `frontend/contracts/` (0 dependência de Streamlit).
   - **Testes de Tela & Fluxos BDD (`streamlit.testing.v1.AppTest` + `respx`):** instanciam páginas reais via `AppTest.from_file("frontend/pages/...")`, simulam entradas de formulário, cliques e respostas HTTP (`200`, `401`, `403`, `409`, `422`, `429`, `500`), validando os **5 estados de UI** e os cenários Gherkin de `docs/ACCEPTANCE-CRITERIA.md`.
2. **Testes Negativos Obrigatórios de Segurança & Multi-Tenancy:**
   - **Isolamento de `@st.cache_data` (Anti-Vazamento Cross-Tenant):** simular execução consecutiva para `tenant_a` e `tenant_b` no mesmo processo Pytest e comprovar que a tela de `tenant_b` **jamais** recebe dados cacheados de `tenant_a`.
   - **Limpeza Volátil em `401` / Logout:** simular resposta `401 Unauthorized` da API via `respx` e comprovar que `at.session_state` foi completamente limpo (zero token ou dado residual em memória).
   - **Anti-Duplo Envio (`Idempotency-Key`):** validar que o request enviado pelo `st.form` contém header `Idempotency-Key` e `X-Correlation-ID`.
   - **Checagem Estática de Higiene:** teste/check garantindo 0 usos de `unsafe_allow_html=True` com variáveis dinâmicas, 0 imports de DB/ORM em `frontend/` e 0 libs de cookies permanentes.
3. **Dados 100% Sintéticos:**
   - Proibido usar dados reais de produção ou chaves verdadeiras nos fixtures de teste.

## 3. Anti-Patterns (NUNCA)
- Usar `@pytest.mark.skip` para contornar falhas de `AppTest` ou reduzir `--cov-fail-under` abaixo de `95`.
- Testar apenas funções auxiliares sem exercitar o ciclo de rerun real via `AppTest`.
- Deixar cache de um teste vazar para outro sem `st.cache_data.clear()` nos fixtures quando necessário (exceto no teste explícito de isolamento cross-tenant!).

## 4. Gate Determinístico (`@judith`)
- [ ] `pytest tests/frontend --cov=frontend --cov-fail-under=95` passa 100% com `0 skipped`.
- [ ] Teste negativo comprova isolamento de `@st.cache_data` entre `tenant_a` e `tenant_b` no mesmo processo Python.
- [ ] Teste comprova limpeza total de `st.session_state` em `401`/logout e 0 cookies permanentes.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Testar tela de faturas Streamlit cobrindo `401`, `422` e isolamento de cache entre tenants.
- **Saída:** Suite Pytest usando `AppTest.from_file` + `respx.mock` verificando que `tenant_a` vê apenas `inv_a`, `tenant_b` vê apenas `inv_b` no mesmo processo, `422` exibe erro de campo amigável e `401` zera `at.session_state` por completo.

