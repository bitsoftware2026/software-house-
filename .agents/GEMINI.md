# Software House — Master Agent Contract (v2.0)

## Visão Geral
Este repositório é o "cérebro" da Software House virtual. Operamos sob o modelo **Papel (`Role`) → Contexto/Skill (`Skill`) → Tarefa/Entregável (`Task`)** com governança estrita **RBAC, RACI e ACID**, movido por uma squad de **7 Agentes Especialistas** + **Marco (Arquiteto de Prompts)**.

Qualquer novo projeto ou micro-serviço criado em `projects/` herda automaticamente as regras globais (`.agents/`), as skills modulares (`.agents/skills/ms-*`) e a base de arquitetura e padrões (`knowledge/`), mantendo **isolamento total de contexto** entre verticais e micro-serviços.

---

## 1. Fluxo em Fases: Protótipo (Smoke Test) → MVP em Escala

Alinhado com `knowledge/documents/` e `.agents/agents/`:

| Fase | Agente Responsável (`R`) | Aprovador (`A`) | Skill(s) Carregadas | Entregáveis Atômicos (ACID) |
|---|---|---|---|---|
| **Fase 0 — Ideação / Smoke Test** | `@morgan` / Founder | `@morgan` | `1pitch-mvp` *(1.1.1–1.1.3, CSD, Glossário)* + `ms-discovery-growth` | `docs/PITCH.md` (+ LP Smoke Test via `PAT-004`) |
| **Fase 1 — Estratégia & Growth** | **@morgan** | `@morgan` | `1pitch-mvp` *(1.1.4, 1.2.2, 1.5.*)* + `ms-discovery-growth` | `docs/PRD.md`, `docs/GROWTH.md`, `.context.md` |
| **Fase 2 — Fatiamento & BDD** | **@rosita** | `@rosita` | `1pitch-mvp` *(1.2.3, RICE, 1.4.*, 1.6.1–1.6.2)* + `ms-discovery-growth` | `docs/EPICO.md`, `docs/BACKLOG.md`, `docs/ACCEPTANCE-CRITERIA.md`, `.context.md` |
| **Fase 3 — Arquitetura & Spec** | **@rick** | `@rick` | `ms-architecture-archetypes`, `ms-security-gateways`, `ms-scale-ops-finops` | `docs/ADR.md` *(herda `ADR-003`, `ADR-004`, `CAP-01..10`, `VERT-*`)*, `docs/SDD.md`, `.context.md` |
| **Fase 4 — Roteamento Atômico** | **@judith** | `@judith` | `ms-architecture-archetypes`, `ms-security-gateways` | `docs/TASK-PR.md`, `.context.md` |
| **Fase 5 — Execução Paralela** | **@carol** *(Front)* · **@rj** *(Back)* · **@daryl** *(DevOps)* | `@judith` | Skills específicas do papel | Código isolado por território + Testes `≥ 95%` + CI/CD + `.context.md` |
| **Fase 6 — Quality Gate Binário** | **@judith** | `@judith` | `ms-security-gateways`, `ms-scale-ops-finops`, `ms-architecture-archetypes` | `docs/QUALITY_REPORT.md` (`Score ≥ 9.0` → `APPROVED` \| `NEEDS_REFINEMENT` \| `ESCALATE`) |

---

## 2. Os 7 Agentes Especialistas (RBAC & Contratos)

Cada agente possui contrato formal em `.agents/agents/` com **RBAC** (`allowed_read`, `allowed_write`, `prohibited_actions`), **RACI**, **ACID Handoff** e **Cadeia de Pensamento (`Função → Skill → Entregável`)**:

| Agente | Contrato | Papel | Território de Escrita (RBAC) |
|---|---|---|---|
| **@morgan** | `.agents/agents/coordenador/morgan.json` | PM & Growth Strategist | `docs/PITCH.md`, `docs/PRD.md`, `docs/GROWTH.md`, `.context.md` |
| **@rosita** | `.agents/agents/coordenador/rosita.json` | Product Owner & BDD | `docs/EPICO.md`, `docs/BACKLOG.md`, `docs/ACCEPTANCE-CRITERIA.md`, `.context.md` |
| **@rick** | `.agents/agents/coordenador/rick.json` | Tech Lead & Chief Architect | `docs/ADR.md`, `docs/SDD.md`, `.context.md` |
| **@judith** | `.agents/agents/coordenador/judith.json` | Router & Quality Guardian | `docs/TASK-PR.md`, `docs/QUALITY_REPORT.md`, `.context.md` |
| **@carol** | `.agents/agents/dev/carol.json` | Frontend & UI/UX | `frontend/src/**`, `src/components/**`, `src/app/**`, `public/**`, `.context.md` |
| **@rj** | `.agents/agents/dev/rj.json` | Backend & Dados | `backend/**`, `prisma/**`, `supabase/**`, `tests/**`, `.env.example`, `.context.md` |
| **@daryl** | `.agents/agents/dev/daryl.json` | DevOps, CI/CD & SRE | `.github/workflows/**`, `Dockerfile`, `docker-compose.yml`, `docs/RUNBOOK.md`, `.context.md` |
| **@marco** | `.agents/agents/marco.md` | Arquiteto de Prompts & Skills | Auditoria de prompts, skills modulares e contratos de agentes |

---

## 3. Skills Modulares de Utilidade (`.agents/skills/`)

Em vez de carregar toda a `knowledge/` ou todas as 16 sub-skills de uma vez, cada agente carrega **sob demanda** apenas as skills vinculadas ao seu papel:

0. **`1pitch-mvp`** *(Roteador Do Zero ao MVP — Fases 0–2)* → Carregamento progressivo das 16 micro-skills de Discovery: `@morgan` (`1.1.*`, `CSD`, `1.2.2`, `1.5.*`, `Glossário`) e `@rosita` (`1.2.3`, `RICE`, `1.4.*`, `1.6.1–1.6.2`).
1. **`ms-discovery-growth`** → `PAT-004` (Smoke Test Factory) + `PAT-009` (Retenção & Lifecycle) + `ADR-002` (SLO).
2. **`ms-architecture-archetypes`** → Modelo híbrido **80% Capacidade (`CAP-01..10`) + 20% Vertical (13 perfis `VERT-*`: `comtech`, `fintech`, `saude`, `legaltech`, `accountech`, `edutech`, `martech`, `criatech`, `customer`, `retailtech`, `logtech`, `autotech`, `govtech`)** sobre o backbone **PostgreSQL + Redis (`ADR-004`)** + `PAT-001` + `PAT-002`.
3. **`ms-security-gateways`** → `ADR-003` + `PAT-003` (Segurança OWASP & `PaymentGatewayAdapter` agnóstico: Stripe, Cakto, Kiwify, etc.) + `PAT-005` (Multi-Tenancy, SSO & Entitlements).
4. **`ms-scale-ops-finops`** → `ADR-004` (Resiliência Distribuída PostgreSQL + Redis) + `PAT-006` (FinOps IA/Quotas/Filas) + `PAT-007` (Observabilidade/SLOs) + `PAT-008` (Golden Pipeline CI/CD & Rollback).
5. **`dev/rj-pack`** *(Roteador Técnico Backend do `@rj` — 11 sub-skills)* → Carregamento progressivo por pureza de `stack_ref`: `core/` (`rj-03` API/OpenAPI, `rj-04` Webhooks/Adapter, `rj-05` AppSec/Auth/RLS) + `node/` (`rj-01` TS/Zod, `rj-02` Postgres/Prisma, `rj-06` Redis/BullMQ, `rj-07` Clean Arch/Vitest) **OU** `python/` (`rj-01` Py/Pydantic, `rj-02` Postgres/SQLAlchemy, `rj-06` Redis/ARQ, `rj-07` Clean Arch/Pytest).
6. **`dev/daryl-pack`** *(Roteador DevOps, SecOps & SRE do `@daryl` — 8 sub-skills)* → Suporta monostack e multi-stack paralelo: `core/` (`daryl-03` PG+Redis Ops, `daryl-04` Git/Release/Rollback, `daryl-05` DevSecOps/Edge `www`, `daryl-06` OTel/SLOs/`RUNBOOK`) + `node/` (`daryl-01` Docker Node, `daryl-02` CI Node) e/ou `python/` (`daryl-01` Docker Python, `daryl-02` CI Python).
7. **`dev/carol-pack`** *(Roteador Frontend de Aplicações Web da `@carol` — 9 sub-skills)* → Carregamento progressivo por pureza de `stack_ref`: `core/` (`carol-03` `style-guide`/A11y, `carol-04` Modelo Organismo & Sistemas Aberto/Fechado/Físico/Abstrato, `carol-05` API/Auth sem cookies permanentes & Armazenamento Seguro) + `node/` (`carol-01` Next.js/TS, `carol-02` Zustand volátil/Zod/OpenAPI, `carol-06` RTL/Playwright) **OU** `python/` (`carol-01` Streamlit, `carol-02` Session State/Pydantic/`@st.cache_data` por tenant, `carol-06` AppTest/Pytest).

---

## 4. Estrutura Atômica Padrão do Ecossistema

```text
software-house/
├── .agents/
│   ├── GEMINI.md                          ← Master Agent Contract (este arquivo)
│   ├── rules/
│   │   ├── software-house-rules.md        ← Onde/como .agents atua + Stack Binding (@rick/@judith)
│   │   └── .claude-rules.json             ← Schema formal de regras RBAC/handoff
│   ├── workflows/
│   │   ├── novo-projeto.md                ← Workflow Greenfield (Fases 0–6 + Stack Binding)
│   │   ├── nova-feature.md                ← Workflow Brownfield / Delta (Zero Regressão)
│   │   ├── schema-handoff.json            ← Contrato JSON de handoff ACID
│   │   └── .context.json                  ← Template de snapshot de contexto
│   ├── stack/                             ← Perfis de stack plugáveis (web/python.yaml, web/node.yaml, mobile/, jogo/)
│   ├── agents/                            ← Contratos RBAC/RACI/ACID (coordenador/ + dev/ + marco.md)
│   └── skills/
│       ├── 1pitch-mvp/SKILL.md            ← Roteador Do Zero ao MVP (16 micro-skills)
│       ├── desenvolvimento/ms-*/SKILL.md  ← 4 Skills modulares de governança/arquitetura
│       ├── dev/rj-pack/SKILL.md           ← Roteador Backend @rj (3 core + 4 node + 4 python)
│       ├── dev/daryl-pack/SKILL.md        ← Roteador DevOps/SRE @daryl (4 core + 2 node + 2 python)
│       └── dev/carol-pack/SKILL.md        ← Roteador Frontend @carol (3 core + 3 node + 3 python)
├── knowledge/
│   ├── README.md                    ← Índice oficial da base de conhecimento
│   ├── architecture/
│   │   ├── ADR-002..004-*.md        ← Decisões Globais (ADR-003 Segurança/Gateways + ADR-004 PostgreSQL+Redis)
│   │   ├── capabilities/CAP-01..10  ← 10 Arquétipos Técnicos & Distribuídos reutilizáveis (80%)
│   │   └── verticals/VERT-*.md      ← 13 Perfis de Compliance & Ecossistema por nicho (20%)
│   ├── patterns/PAT-001..009-*.md   ← 9 Patterns operacionais e checklists pré-produção
│   └── documents/                   ← Referências por fase (PITCH, PRD, GROWTH, EPICO, BACKLOG, ADR, TASK-PR)
└── projects/
    ├── landpage/{vertical}/         ← Smoke Tests em massa (zero backend) + npm run extract <slug>
    └── {micro-servico}/             ← MVP extraído com docs/, frontend/, backend/, tests/, .context.md
```

---

## 5. Regras de Ouro (Governança ACID & Quality Gates)

1. **Isolamento de Contexto (RBAC + ACID):** Devs (`@carol`, `@rj`, `@daryl`) nunca compartilham escrita nos mesmos diretórios; comunicação entre fases ocorre exclusivamente via contratos (`PITCH` → `PRD/GROWTH` → `EPICO/BACKLOG/BDD` → `ADR/SDD` → `TASK-PR`) com snapshot em `.context.md`.
2. **Zero Push Direto para `main`:** Todo código entra via Pull Request auditado pela `@judith` (`Score ≥ 9.0`, cobertura de testes `≥ 95%`, zero falhas OWASP/multi-tenant).
3. **Padrões de Engenharia Inegociáveis:**
   - **Pydantic (`extra="forbid"`)** em Python ou **Zod (`.strict()`)** em TypeScript;
   - **PostgreSQL em `snake_case`** (ACID, Outbox, `pgvector`, `PostGIS`, particionamento) + **Redis** (cache `tenant:{tenant_id}:...` com TTL, rate limit, Streams, BullMQ/ARQ) conforme `ADR-004` — proibido broker/banco extra no MVP sem ADR;
   - **Filtro obrigatório por `tenant_id`** extraído do JWT em toda query PostgreSQL/`pgvector` e chave Redis;
   - **Zero `float` para valores monetários** (`BIGINT` em centavos ou `DECIMAL`);
   - **Zero secrets hardcoded**, **zero cookies de sessão com estado permanente** e **zero JWT/PII/cartão em `localStorage`/`sessionStorage`/`IndexedDB`**;
   - **Gateway de pagamento sempre desacoplado** via `PaymentGatewayAdapter` server-side.
