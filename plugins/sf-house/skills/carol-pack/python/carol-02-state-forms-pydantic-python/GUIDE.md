---
name: carol-02-state-forms-pydantic-python
description: st.session_state tipado e volátil (zero cookies permanentes), validação Pydantic v2 (extra='forbid'), cliente httpx resiliente e blindagem multi-tenant de @st.cache_data para web/python.yaml (@carol).
---

# Sub-Skill Python: Session State, Pydantic & Multi-Tenant Cache (`carol-02-state-forms-pydantic-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (Python 3.12+, Streamlit `session_state`, Pydantic v2 `extra="forbid"`, `httpx`).
- **Herda:** `ADR-003` (Isolamento Multi-Tenant), `ADR-004` (Timeouts & Tracing), `PAT-005`, `core/carol-05` (zero cookies de sessão permanente).

## 2. Padrão Canônico de Execução
1. **`st.session_state` Tipado, Volátil & Sem Cookies Permanentes:**
   - Encapsular o estado da sessão em uma classe/modelo tipado (`AppSessionState`) acessado por helpers dedicados (`get_session()`, `clear_session()`), eliminando chaves string soltas pelo código.
   - `st.session_state` vive **apenas na memória volátil da conexão WebSocket ativa** do usuário (zero plugins de cookies persistentes como `extra_streamlit_components.CookieManager` guardando JWT/sessão permanente e zero gravação de dados sensíveis em disco/arquivo local).
   - No logout ou ao receber `401 Unauthorized` da API, chamar `clear_session()` limpando 100% das chaves do `st.session_state` e chamando `st.rerun()`.
2. **Blindagem Multi-Tenant Obrigatória em `@st.cache_data` (CRÍTICO):**
   - **Atenção:** No Streamlit, `@st.cache_data` e `@st.cache_resource` são **compartilhados globalmente entre TODOS os usuários** no mesmo processo Python.
   - **Regra Inegociável:**
     - **PROIBIDO** usar `@st.cache_data` sem passar `tenant_id: str` (e `user_id: str` quando aplicável) como parâmetro explícito de chave de cache e **TTL curto** (`ttl=60`, `show_spinner=False`).
     - **PROIBIDO** cachear dados altamente sensíveis (PII clínica/jurídica, tokens, segredos) em `@st.cache_data` — buscar sempre sob demanda via API autenticada.
     - `@st.cache_resource` serve **apenas** para clientes stateless compartilháveis (ex.: instância base de configuração), nunca para estado autenticado de um usuário.
3. **Validação Pydantic v2 (`extra="forbid"`) & Cliente `httpx`:**
   - Todo `st.form` valida os campos com modelo Pydantic `ConfigDict(extra="forbid")` antes de chamar `api_client`, exibindo erros por campo.
   - `api_client` usa `httpx.Client(timeout=httpx.Timeout(10.0, connect=3.0))` enviando `Authorization: Bearer <volatile_token>` (ou cabeçalho de sessão efêmera BFF), `X-Correlation-ID` e `Idempotency-Key` (UUID v4) em mutações, tratando RFC 9457 (`401/403/409/422/429`).

## 3. Anti-Patterns (NUNCA)
- Usar `@st.cache_data` em `def fetch_invoices(): ...` lendo `st.session_state` por dentro sem receber `tenant_id` como argumento (causa vazamento imediato de dados do Tenant A para o Tenant B!).
- Instalar componentes de terceiros para salvar JWT em cookies permanentes ou `localStorage` via iframe JS.
- Executar mutação `POST` solta no rerun do Streamlit sem `st.form` + `Idempotency-Key` (cada interação na tela dispara rerun e pode duplicar transações).

## 4. Gate Determinístico (`@judith`)
- [ ] 100% das funções decoradas com `@st.cache_data` para dados de negócio recebem `tenant_id` explícito + `ttl` curto (zero vazamento cross-tenant).
- [ ] Zero bibliotecas de cookie permanente ou persistência de tokens/PII em disco/browser.
- [ ] Mutações rodam exclusivamente dentro de `st.form` com validação Pydantic `extra="forbid"` e `Idempotency-Key`.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Listagem cacheada de métricas por tenant + formulário de aprovação em Streamlit.
- **Saída:** `@st.cache_data(ttl=60)` em `def load_tenant_metrics(tenant_id: str, period: str, _token: str) -> MetricsOut:` (chave isolada por `tenant_id`, `_token` não hashado em cache) + `with st.form("approve_form"):` validando `ApprovePayload(extra="forbid")` e enviando `Idempotency-Key` via `httpx`.

