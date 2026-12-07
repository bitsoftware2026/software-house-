# Workflow: Novo Projeto (Greenfield — Do Zero ao MVP em Produção)

- **Definido por:** `@rick` & `@judith`
- **Quando usar:** Ao iniciar qualquer novo Micro SaaS, protótipo Smoke Test ou produto do zero em `projects/{novo-projeto}/`.
- **Regras aplicáveis:** `.agents/rules/software-house-rules.md` + `.agents/workflows/schema-handoff.json`.

---

## Fluxo Sequencial em 6 Fases (Handoff ACID)

### Fase 0 — Ideação, Domínio & Smoke Test
- **Agente (`R`):** `@morgan` (+ Founder)
- **Skills:** `1pitch-mvp` (`1.1.1`–`1.1.3`, `1.2.1CSD`, `1.6.3glossario`) + `desenvolvimento/ms-discovery-growth` + perfil da vertical (`knowledge/architecture/verticals/VERT-*.md`)
- **Entregáveis:** `docs/PITCH.md` (+ LP Smoke Test em `projects/landpage/{vertical}/` via `PAT-004`)
- **Gate de Avanço:** Proposta de valor clara, glossário ubíquo, compliance inicial da vertical mapeado e (para SaaS em massa) validação de demanda no Smoke Test.

### Fase 1 — Estratégia de Produto & Growth
- **Agente (`R`):** `@morgan`
- **Skills:** `1pitch-mvp` (`1.1.4contabilidade`, `1.2.2avaliacao`, `1.5.*`) + `desenvolvimento/ms-discovery-growth`
- **Entregáveis:** `docs/PRD.md`, `docs/GROWTH.md`, `.context.md`
- **Gate de Avanço:** North Star Metric definida, Unit Economics viáveis (`LTV:CAC ≥ 3:1`) e monetização (Core + Bump + Upsell).

### Fase 2 — Requisitos, Priorização RICE, Épicos & BDD
- **Agente (`R`):** `@rosita`
- **Skills:** `1pitch-mvp` (`1.2.3requisitos`, `1.3.1rice`, `1.4.*`, `1.6.1flow`, `1.6.2produto`) + `desenvolvimento/ms-discovery-growth`
- **Entregáveis:** `docs/EPICO.md`, `docs/BACKLOG.md`, `docs/ACCEPTANCE-CRITERIA.md`, `.context.md`
- **Gate de Avanço:** Escopo do MVP cortado via RICE; 100% das stories com cenários Gherkin binários.

### Fase 3 — Arquitetura (80/20), Stack Binding & SDD
- **Agente (`R`):** `@rick`
- **Skills:** `desenvolvimento/ms-architecture-archetypes`, `desenvolvimento/ms-security-gateways`, `desenvolvimento/ms-scale-ops-finops`
- **Stack Binding & Backbone Obrigatório:** Selecionar 1 perfil em `.agents/stack/` (ex.: `.agents/stack/web/node.yaml` ou `.agents/stack/web/python.yaml`), ancorar a camada distribuída em **PostgreSQL + Redis (`ADR-004`)** e registrar `stack_ref` em `docs/ADR.md`, `docs/SDD.md` e `.context.md`.
- **Entregáveis:** `docs/ADR.md` *(declarando `stack_ref`, `ADR-003`, `ADR-004`, `CAP-01..10`, `VERT-*`)*, `docs/SDD.md`, `.context.md`
- **Gate de Avanço:** Schemas PostgreSQL `snake_case` (Outbox/`pgvector`/`PostGIS` quando aplicável), namespaces/filas Redis por `tenant_id`, validação estrita da stack escolhida (Zod ou Pydantic), OpenAPI 3.0 e `PaymentGatewayAdapter` definidos.

### Fase 4 — Roteamento Atômico (`TASK-PR`)
- **Agente (`R`):** `@judith`
- **Skills:** `desenvolvimento/ms-architecture-archetypes`, `desenvolvimento/ms-security-gateways`
- **Entregáveis:** `docs/TASK-PR.md`, `.context.md`
- **Gate de Avanço:** Tasks isoladas sem sobreposição de diretórios entre `@carol` (Front), `@rj` (Back) e `@daryl` (DevOps), todas vinculadas ao `stack_ref` e aos cenários BDD.

### Fase 5 — Execução Paralela por Território
- **Agentes (`R`):** `@carol` (Frontend) · `@rj` (Backend/Dados) · `@daryl` (DevOps/CI-CD/SRE)
- **Regra de Stack & Resiliência:** Seguem estritamente o `stack_ref` do `docs/ADR.md` e o backbone **PostgreSQL + Redis (`ADR-004`)** (timeouts, retries com backoff+jitter, circuit breaker, rate limit distribuído, Outbox/DLQ e `/ready` validando DB + Redis).
- **Entregáveis:** Código isolado + Migrações `snake_case` + Testes `≥ 95%` + Golden Pipeline (`PAT-008`) + `.context.md`.

### Fase 6 — Quality Gate Binário
- **Agente (`R`/`A`):** `@judith`
- **Skills:** `desenvolvimento/ms-security-gateways`, `desenvolvimento/ms-scale-ops-finops`, `desenvolvimento/ms-architecture-archetypes`
- **Entregáveis:** `docs/QUALITY_REPORT.md` (`Score ≥ 9.0`, conformidade `ADR-003`, `ADR-004` e `CAP-01..10` → `APPROVED` | `NEEDS_REFINEMENT` | `ESCALATE` após 3 reprovações).

