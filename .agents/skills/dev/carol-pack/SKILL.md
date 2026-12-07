---
name: carol-pack
description: Roteador modular (Progressive Disclosure) dos pacotes técnicos de engenharia frontend da @carol para aplicações web da Software House (Web Node Next.js/TS e Web Python Streamlit), estruturado por pureza de stack (node/ vs. python/) + core/ (Design System/A11y, Modelo Organismo & Teoria de Sistemas, API/Auth sem cookies permanentes & Armazenamento Seguro).
---

# Skill Roteadora: Frontend Engineering Pack (`carol-pack`)

## 1. Princípio de Pureza de Stack & Foco em Software Real (`@rick` + `@judith` + `@marco`)
Este pacote rege **aplicações web de produção da Software House** (dashboards multi-tenant, consoles operacionais, workflows e apps conectados a APIs) — **não** é um molde genérico de landing page.
1. Leia `stack_ref` em `docs/ADR.md`:
   - Se `stack_ref: .agents/stack/web/node.yaml` **ou** `stack_ref.frontend: .agents/stack/web/node.yaml` → carregue **apenas** `node/*` + os módulos `core/` da task atual (nunca `python/`).
   - Se `stack_ref: .agents/stack/web/python.yaml` (monostack Python/Streamlit) → carregue **apenas** `python/*` + os módulos `core/` da task atual (nunca `node/`).
2. **Regra de Sessão & Armazenamento:** Proibido cookie de sessão com estado permanente no cliente e proibido salvar tokens/PII em `localStorage`, `sessionStorage` ou `IndexedDB`.

---

## 2. Catálogo Oficial de Sub-Skills (`carol-pack`)

### A. Pacote Puro Web Node.js / TypeScript (`stack_ref: .agents/stack/web/node.yaml`)
- `node/carol-01-nextjs-ts-architecture-node/SKILL.md` — Next.js App Router (RSC vs. Client na folha), TypeScript 5 strict (zero `any`), Tailwind CSS com tokens de `knowledge/style-guide/` e Web Vitals.
- `node/carol-02-state-forms-openapi-node/SKILL.md` — Client tipado via `OpenAPI 3.0` (`openapi-typescript`), formulários com Zod (`.strict()`), Zustand estritamente volátil em memória (zero `persist` com sessão/PII) e SSE/WebSocket (`CAP-01`/`CAP-07`).
- `node/carol-06-testing-rtl-playwright-node/SKILL.md` — Vitest/Jest + React Testing Library (`≥ 95%`), Playwright E2E mapeado ao Gherkin (`docs/ACCEPTANCE-CRITERIA.md`), `axe-core` e scan de bundle proibindo cookies permanentes/secrets.

### B. Pacote Puro Web Python / Streamlit (`stack_ref: .agents/stack/web/python.yaml`)
- `python/carol-01-streamlit-architecture-python/SKILL.md` — Streamlit Multi-Page modular (`pages/`, `components/`), Python 3.12+ strict type hints (`ruff` + `mypy`), tema via `.streamlit/config.toml` e defesa estrita anti-XSS.
- `python/carol-02-state-forms-pydantic-python/SKILL.md` — `st.session_state` tipado/volátil limpo no logout, Pydantic v2 (`extra="forbid"`), cliente `httpx` para API FastAPI (zero acesso direto ao DB) e `@st.cache_data` obrigatoriamente escopado por `(tenant_id, user_id)` + TTL curto.
- `python/carol-06-testing-apptest-python/SKILL.md` — Streamlit `AppTest` + `pytest --cov=frontend --cov-fail-under=95` + `respx` cobrindo BDD, erros RFC 9457 e isolamento de cache/sessão entre tenants.

### C. Pacotes Core Agnósticos de Runtime (Usados em Web Node e Web Python)
- `core/carol-03-design-system-a11y/SKILL.md` — Consumo sob demanda de `knowledge/style-guide/` (1 guia por projeto), 5 estados de UI (`loading`, `empty`, `error`, `success`, `permission_denied`), acessibilidade WCAG 2.1 AA e diretriz Brand-Neutral.
- `core/carol-04-system-organism-architecture/SKILL.md` — **Modelo Organismo** (`Átomos → Moléculas → Organismos → Sistemas`) + classificação sistêmica (**Sistema Abstrato**, **Físico**, **Fechado** [núcleo puro] e **Aberto** [fronteira de I/O e eventos `lifecycle.*` sem PII]).
- `core/carol-05-api-auth-storage-security/SKILL.md` — **API, Endpoints, Autenticação & Armazenamento Seguro:** sessão efêmera sem cookies permanentes, contrato OpenAPI 3.0, RFC 9457, `Idempotency-Key`, anti-XSS/CSRF e zero PII/tokens em storage persistente no cliente.

---

## 3. Atalho de Carga por Tipo de Task (`docs/TASK-PR.md`)

| Tipo de Task no `TASK-PR.md` | Sub-skills Carregadas (`<stack>` = `node` ou `python`) | Referência `knowledge/` |
|---|---|---|
| **Estrutura de App, Layout & Design System** | `<stack>/carol-01-*` + `core/carol-03-*` + `core/carol-04-*` | `style-guide/*`, `PAT-001`, `VERT-*` |
| **Formulários, Estado, Consumo de API & Auth** | `<stack>/carol-02-*` + `core/carol-05-*` | `ADR-003`, `ADR-004`, `PAT-003`, `PAT-005` |
| **Fluxos Realtime/IA, Onboarding & Lifecycle** | `<stack>/carol-02-*` + `core/carol-04-*` + `core/carol-05-*` | `CAP-01`, `CAP-07`, `PAT-009` |
| **Suíte de Testes BDD (`≥ 95%`) & Hardening** | `<stack>/carol-06-*` + `core/carol-05-*` | `ADR-003`, `PAT-003`, `PAT-005` |

---

## 4. Guardrails ACID & Auditoria (`@rick` & `@judith`)
- **Pureza & Isolamento:** `@carol` atua apenas em `frontend/` (ou `src/` UI), seguindo exatamente o `stack_ref` do `docs/ADR.md` e jamais acessando banco de dados diretamente.
- **Evidência:** Todo PR registra em `.context.md` quais sub-skills `carol-*` foram usadas e a prova dos gates (lint, typecheck, cobertura `≥ 95%`, zero cookies de sessão permanente e zero secrets/PII no client).

