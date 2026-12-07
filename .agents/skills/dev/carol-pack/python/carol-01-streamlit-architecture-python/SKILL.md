---
name: carol-01-streamlit-architecture-python
description: Arquitetura modular de aplicações web em Streamlit Multi-Page, Python 3.12+ strict type hints (ruff + mypy), tema via .streamlit/config.toml (knowledge/style-guide/), Modelo Organismo e defesa anti-XSS para web/python.yaml (@carol).
---

# Sub-Skill Python: Streamlit Multi-Page Architecture (`carol-01-streamlit-architecture-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (Python 3.12+ Strict Type Hints, Streamlit Multi-Page, Ruff, Mypy).
- **Herda:** `PAT-001` (Clean Architecture), `core/carol-03`, `core/carol-04` (Modelo Organismo & Sistemas), `knowledge/style-guide/*`.
- **Regra de Pureza:** Usar exclusivamente em projetos monostack Python (`stack_ref: web/python.yaml`). **Nunca** misturar com `node/carol-*`.

## 2. Padrão Canônico de Execução
1. **Anatomia de Pastas pelo Modelo Organismo + Sistemas (`frontend/`):**
   - `frontend/contracts/` *(Sistema Abstrato)* — Schemas Pydantic v2 (`extra="forbid"`), modelos de estado de sessão e enums de FSM.
   - `frontend/domain/` *(Sistema Fechado)* — Formatadores puros (centavos `int → R$`), validadores e mapeadores de erro RFC 9457 (0 import de `streamlit` ou `httpx`).
   - `frontend/components/atoms/` & `molecules/` *(Sistema Fechado)* — Componentes Streamlit puros recebendo dados prontos (zero chamadas HTTP internas).
   - `frontend/components/organisms/` & `frontend/pages/` *(Sistema Aberto / Físico)* — Módulos conectados ao cliente `httpx` da API FastAPI, tratando os **5 estados de UI** (`st.spinner`, empty state, `st.error` sem stack trace, sucesso e `403 permission_denied`).
   - `frontend/services/api_client.py` *(Fronteira Aberta)* — Único ponto de comunicação HTTP com o backend FastAPI.
2. **Design System & Tema Controlado (`.streamlit/config.toml`):**
   - Aplicar cores, tipografia e superfícies do guia declarado em `knowledge/style-guide/<guia>.md` via `.streamlit/config.toml` (`primaryColor`, `backgroundColor`, `secondaryBackgroundColor`, `textColor`, `font`).
   - Navegação declarativa moderna (`st.navigation` + `st.Page`) filtrando páginas visíveis conforme `entitlements[]` do usuário autenticado (nunca ocultando segurança apenas na UI — o backend valida RBAC).
3. **Tipagem Estrita & Defesa Anti-XSS:**
   - Python 3.12+ com anotações completas em 100% das funções (`ruff check .` + `mypy frontend/`).
   - **PROIBIDO** usar `st.markdown(..., unsafe_allow_html=True)` interpolando qualquer dado vindo de usuário, banco ou API (risco direto de XSS). Usar exclusivamente widgets nativos do Streamlit ou CSS estático constante sem variáveis externas.

## 3. Anti-Patterns (NUNCA)
- Importar `sqlalchemy`, `asyncpg` ou consultar PostgreSQL diretamente dentro de arquivos `frontend/` (quebra fronteira de API/RBAC da `@carol`).
- Concentrar toda a aplicação em um único `app.py` monolítico sem separação Abstrato/Fechado/Aberto.
- Usar `unsafe_allow_html=True` com f-strings contendo dados dinâmicos.

## 4. Gate Determinístico (`@judith`)
- [ ] `ruff check frontend/` e `mypy frontend/` passam com 0 erros.
- [ ] Zero imports de ORM/DB (`sqlalchemy`, `psycopg`, `asyncpg`, `redis`) em `frontend/`.
- [ ] Zero usos de `unsafe_allow_html=True` com dados dinâmicos e `.streamlit/config.toml` alinhado ao `style-guide`.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Console operacional Python/Streamlit para auditoria de documentos (`VERT-legaltech`).
- **Saída:** `frontend/app.py` com `st.navigation`, `.streamlit/config.toml` com tokens do `style-guide`, `frontend/components/organisms/audit_table.py` consumindo `api_client.list_documents()` com `st.spinner`, empty state, alerta amigável em erro RFC 9457 e zero HTML inseguro.

