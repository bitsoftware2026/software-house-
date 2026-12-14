---
trigger: always_on
description: Regras globais de governança da Software House, fronteiras RBAC de .agents/, Stack Binding e gates de segurança/telemetria (ADR-003, ADR-004, PAT-010).
---

# Software House Rules — Governança Global, Atuação de `.agents/` e Stack Binding

- **Autores:** `@rick` (Chief Architect) & `@judith` (Quality Guardian)
- **Escopo:** Todos os projetos sob `projects/` e toda a governança em `.agents/`
- **Complementa:** `.agents/rules/.claude-rules.json`, `GEMINI.md` e `knowledge/MASTER_CONTRACT.md`

---

## 1. Onde `.agents/` Atua vs. Onde NÃO Atua (Fronteira de Escopo)

| Diretório | Papel no Ecossistema | Quem Pode Editar (RBAC) |
|---|---|---|
| `.agents/` *(raiz)* | **Cérebro Global:** contratos de agentes, skills, stacks, rules e workflows compartilhados por todos os projetos. | Apenas mudanças explícitas de governança (`@marco`, `@rick`, `@judith`). **Nunca** alterado durante sprint de um projeto específico. |
| `knowledge/` *(raiz)* | **Memória Arquitetural:** ADRs globais (`ADR-002..004`), Arquétipos (`CAP-01..10`), 13 Verticais (`VERT-*`) e Patterns (`PAT-001..010`). | Atualizado apenas quando uma decisão vira padrão global da Software House. |
| `evals/` & `control-plane/` | **Eval Suite & Control Plane Determinístico:** Golden Datasets (`e1..e4`) e validadores dos bloqueadores (`c1`, `v1`, `f1`, `f2`, `v2`). | Governado por `@judith`, `@rick` e `@marco` (execução automática no CI/CD). |
| `projects/landpage/{vertical}/` | **Fábrica de Smoke Tests:** LPs zero-backend para validar demanda (Core + Order Bump + Upsell). | `@morgan`, `@rosita`, `@carol`, `@judith`. |
| `projects/{micro-servico}/` | **Território Isolado de Execução:** cada projeto possui seus próprios `docs/`, `frontend/`, `backend/`, `tests/` e `.context.md`. | Devs e coordenadores restritos aos seus caminhos RBAC dentro **apenas** daquele projeto. |

---

## 2. Regras Inegociáveis de Atuação (`@judith` Enforcement)

1. **Single Role per Session:** Cada turno/sessão assume **1 único papel** (`.agents/agents/*.json`), carregando apenas suas `attached_skills` e respeitando `allowed_read` / `allowed_write`.
2. **Handoff ACID Obrigatório:** Nenhuma fase inicia sem ler o `.context.md` do projeto e nenhuma fase fecha sem atualizar `.context.md` conforme `.agents/workflows/schema-handoff.json`.
3. **Zero Push Direto em `main`:** Todo código passa por PR com CI verde (< 5 min), cobertura `≥ 95%`, Semgrep SAST limpo e `QUALITY_REPORT.md` com **Score ≥ 9.0** (`APPROVED`).
4. **Zero Regressão em Projetos Existentes:** Atualizações com novas features jamais podem quebrar contratos públicos existentes, migrações de banco (usar *expand-and-contract* do `PAT-008`) ou testes anteriores.
5. **Isolamento Multi-Tenant, Sessão Efêmera & Segurança (`ADR-003`):** Filtro `tenant_id` sempre extraído do JWT; zero `float` para dinheiro; **zero cookies de sessão com estado permanente**; zero secrets/JWT/PII em `localStorage`/`sessionStorage`/`IndexedDB`; `@st.cache_data` sempre escopado por `tenant_id`; gateway de pagamento sempre via `PaymentGatewayAdapter` server-side.
6. **Backbone Distribuído Canônico (`ADR-004` — PostgreSQL + Redis):** Todo micro-serviço usa **PostgreSQL** (ACID, *Transactional Outbox*, `pgvector`, `PostGIS`, `tsvector`, particionamento) + **Redis** (cache `tenant:{tenant_id}:...` com TTL, rate limit distribuído, Pub/Sub, Streams, filas BullMQ/ARQ + DLQ). É proibido introduzir brokers ou bancos extras (Kafka, RabbitMQ, Elasticsearch, MongoDB) no MVP sem ADR explícito comprovando gargalo.
7. **GenAI Telemetry, Bloqueadores Pré-Produção & Eval Suite (`PAT-010`):** Todo fluxo de IA/agentes exige os 4 bloqueadores absolutos validados por script (`run_preprod_gates.py`): **`c1`** (esquema rígido na entrada/saída), **`v1`** (*version pinning* sem `-latest`), **`f1`** (`max_steps`, timeout e teto de custo/tokens) e **`f2`** (isolamento no banco via PostgreSQL RLS + `tenant_id`, nunca no prompt), além de **`v2`** (versionamento no Git) e **Eval Suite (`e1..e4`)** via `check_eval_datasets.py`. Na v1, a melhoria contínua segue **`2pitch-mvp`** (`SDCA → Ishikawa → PDCA → 5W2H → CMMI`) com leitura semanal de **30 traces reais**; automações v2 (`llm_as_a_judge`, drift dashboard, roteamento multi-provedor) só são liberadas a partir de **CMMI Nível 4**.

---

## 3. Regra de Integração de Stack (Stack Binding)

As definições de stack ficam centralizadas em `.agents/stack/`:
- Web Python: `.agents/stack/web/python.yaml`
- Web Node/TypeScript: `.agents/stack/web/node.yaml`
- Mobile: `.agents/stack/mobile/mobile.yaml`
- Jogos: `.agents/stack/jogo/jogo.yaml`

### Como o Stack Binding Funciona no Fluxo
1. **Seleção (`@rick` na Fase 3):** O `@rick` lê o(s) YAML(s) em `.agents/stack/` e grava `stack_ref` no cabeçalho de `docs/ADR.md`, `docs/SDD.md` e `.context.md`:
   - **Monostack:** `stack_ref: ".agents/stack/web/node.yaml"` (ou `web/python.yaml`).
   - **Multi-Stack (Composição por Camada — ex.: Backend Python + Frontend Next.js):**
     ```yaml
     stack_ref:
       backend: ".agents/stack/web/python.yaml"
       frontend: ".agents/stack/web/node.yaml"
       contract_bridge: "OpenAPI 3.0"
     ```
     *Regra:* **Nunca** criar arquivos YAML híbridos misturando linguagens; sempre compor perfis puros por território (`@rj` → `backend`, `@carol` → `frontend`, `@daryl` → jobs paralelos no CI).
2. **Tradução Automática de Contratos (`@rj`, `@carol`, `@daryl` na Fase 5):**

| Dimensão | Se `stack_ref: web/node.yaml` | Se `stack_ref: web/python.yaml` |
|---|---|---|
| **Linguagem & Runtime** | TypeScript strict + Node.js (LTS) | Python 3.11+ + FastAPI (ASGI async) |
| **Validação Estrita (`PAT-003`)** | **Zod (`.strict()`)** | **Pydantic v2 (`extra="forbid"`)** |
| **ORM & Banco (`snake_case` + `ADR-004`)** | **Prisma** + PostgreSQL (Supabase: Outbox, `pgvector`, `PostGIS`, `tsvector`) | **SQLAlchemy Async** + PostgreSQL (Supabase: Outbox, `pgvector`, `PostGIS`, `tsvector`) |
| **Frontend** | React 18+ / Next.js + Zustand | Streamlit *(ou Next.js híbrido se declarado em ADR)* |
| **Cache, Streams, Rate Limit & Filas (`ADR-004` / `PAT-006`)** | **Redis** (Cache/Rate Limit/PubSub/Streams) + **BullMQ** workers/DLQ | **Redis** (Cache/Rate Limit/PubSub/Streams) + **ARQ/Celery** workers/DLQ |
| **Skill Pack Backend (`@rj`)** | `.agents/skills/dev/rj-pack/node/*` + `core/*` | `.agents/skills/dev/rj-pack/python/*` + `core/*` |
| **Skill Pack DevOps/SRE (`@daryl`)** | `.agents/skills/dev/daryl-pack/node/*` + `core/*` | `.agents/skills/dev/daryl-pack/python/*` + `core/*` *(paralelos em multi-stack)* |
| **Skill Pack Frontend (`@carol`)** | `.agents/skills/dev/carol-pack/node/*` + `core/*` | `.agents/skills/dev/carol-pack/python/*` + `core/*` |
| **Testes (`≥ 95%`) & Lint** | Jest/Vitest + ESLint + `tsc --noEmit` | Pytest + pytest-cov + Ruff + Mypy |

3. **Auditoria de Stack (`@judith` nas Fases 4 e 6):** A `@judith` verifica se os arquivos, bibliotecas, ORM, validador e pipeline do PR correspondem exatamente ao `stack_ref` travado no `docs/ADR.md`. Qualquer desvio não justificado em ADR resulta em `NEEDS_REFINEMENT`.

