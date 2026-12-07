# Workflow: Atualização de Projeto com Novas Features (Brownfield / Delta)

- **Definido por:** `@rick` & `@judith`
- **Quando usar:** Ao adicionar novas funcionalidades, integrações, Order Bumps/Upsells ou evoluções em um projeto **já existente** em `projects/{projeto}/`.
- **Princípio:** Fluxo **Delta (Incremental)** — não recria `PITCH.md` nem refaz arquitetura do zero; valida impacto, preserva compatibilidade retroativa e exige **zero regressão**.

---

## Fluxo Incremental em 5 Etapas (Delta ACID)

### Etapa 1 — Diagnóstico de Impacto & Delta de Produto
- **Agentes (`R`):** `@morgan` (se impactar monetização/KPI) + `@rosita` (obrigatório para toda nova feature)
- **Leitura Obrigatória:** `.context.md` + `docs/PRD.md` + `docs/GROWTH.md` + `docs/EPICO.md` existentes.
- **Skills:** `1pitch-mvp` (`1.2.3requisitos`, `1.3.1rice`, `1.4.1caso-uso`, `1.4.2epico`) + `2pitch-mvp` (`5W2H` / `PDCA` para melhoria contínua) + `desenvolvimento/ms-discovery-growth`.
- **Entregáveis Delta:**
  - Novo Épico ou Story adicionados em `docs/EPICO.md` e `docs/BACKLOG.md` (com score RICE);
  - Novos cenários Gherkin anexados em `docs/ACCEPTANCE-CRITERIA.md` (sem apagar cenários legados que garantem regressão);
  - Snapshot em `.context.md`.

### Etapa 2 — Avaliação Arquitetural & Conformidade de Stack (`@rick`)
- **Agente (`R`):** `@rick`
- **Leitura Obrigatória:** `docs/ADR.md` (verificar `stack_ref` já travado: ex. `web/node.yaml` ou `web/python.yaml`), `docs/SDD.md` e código/schema atual.
- **Skills:** `desenvolvimento/ms-architecture-archetypes`, `desenvolvimento/ms-security-gateways`, `desenvolvimento/ms-scale-ops-finops`.
- **Regras de Evolução Segura:**
  - **Banco de Dados (PostgreSQL):** Mudanças de schema devem seguir *expand-and-contract* (`PAT-008`) — nunca quebrar colunas em uso em produção.
  - **Resiliência & Backbone Distribuído (`ADR-004`):** Novas capacidades assíncronas, vetoriais, geo, FSM ou analíticas (`CAP-06..10`) devem reutilizar **PostgreSQL + Redis** (Outbox, `pgvector`, `PostGIS`, Redis Streams/BullMQ/ARQ) com chaves prefixadas por `tenant_id` e TTL.
  - **API:** Manter retrocompatibilidade (novos campos opcionais ou versionamento `/v2` se houver breaking change).
  - **Stack Lock:** A nova feature **herda obrigatoriamente** o `stack_ref` do projeto. Introduzir uma nova tecnologia/broker/banco exige novo `ADR-00X` explícito em `docs/ADR.md` comprovando gargalo real.
- **Entregáveis Delta:** Atualização de `docs/SDD.md` (+ novo `ADR-00X` em `docs/ADR.md` apenas se houver decisão estrutural nova) + `.context.md`.

### Etapa 3 — Delta Routing (`@judith`)
- **Agente (`R`):** `@judith`
- **Ação:** Gera novo bloco de sprint/feature em `docs/TASK-PR.md` acionando **somente os agentes necessários** (ex.: se a feature for só UI, aciona apenas `@carol`; se incluir nova tabela/rota/quota, aciona `@rj` + `@carol` + `@daryl`).

### Etapa 4 — Execução Isolada + Suíte de Regressão
- **Agentes (`R`):** `@carol` / `@rj` / `@daryl` (conforme `docs/TASK-PR.md`)
- **Regras Obrigatórias:**
  - Seguir estritamente o `stack_ref` (ex.: Zod/Prisma em `node.yaml` ou Pydantic/SQLAlchemy em `python.yaml`);
  - Escrever testes novos (`≥ 95%` nos arquivos alterados) **E** rodar 100% da suíte existente garantindo **zero regressão**.

### Etapa 5 — Quality Gate Delta (`@judith`)
- **Agente (`R`/`A`):** `@judith`
- **Critérios Binários:**
  - [ ] Zero breaking change não documentada em API ou banco;
  - [ ] 100% dos testes antigos + novos passando (cobertura `≥ 95%`);
  - [ ] Conformidade com `stack_ref`, `ADR-003` (multi-tenant/OWASP), `ADR-004` (resiliência PostgreSQL + Redis), `CAP-01..10` e `PAT-003..009`;
  - [ ] `docs/QUALITY_REPORT.md` emitido com **Score ≥ 9.0** (`APPROVED`).

