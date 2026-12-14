# Knowledge Base — Squad Multi-Agente

Esta pasta contém a base de conhecimento centralizada do squad para padrões de arquitetura, lições aprendidas e governança de código sanitizado.

## Estrutura

```
knowledge/
├── documents/                 ← Casos de referência, PRDs e especificações funcionais
├── patterns/                  ← Patterns operacionais e checklists pré-produção (PAT-001..010)
├── style-guide/               ← 80+ Guias de Design System & Tokens (consumidos sob demanda 1 por projeto pela @carol)
└── architecture/              ← Architecture Decision Records (ADRs)
    ├── ADR-002..004-*.md      ← Decisões Globais (valem para todos os projetos; incl. PostgreSQL + Redis)
    ├── capabilities/          ← 10 Arquétipos Técnicos & Distribuídos reutilizáveis entre nichos (CAP-01..10)
    └── verticals/             ← 13 Perfis de Compliance & Ecossistema por nicho (VERT-*)
```

## Diretrizes de Utilização do Squad

### Para Rick (Tech Lead & Chief Architect)
1. Consulte `documents/` ao realizar triagem, novos escopos ou refatorações de produto.
2. Consulte `architecture/` aplicando o modelo híbrido **80% Capacidade + 20% Vertical** sobre o backbone canônico **PostgreSQL + Redis**:
   - **Globais:** [`ADR-002`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/ADR-002-monorepo-financas-slo.md), [`ADR-003`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/ADR-003-seguranca-apis-microservicos-e-pagamentos.md), [`ADR-004`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/ADR-004-resiliencia-sistemas-distribuidos.md)
   - **Capacidades (`capabilities/`):** [`CAP-01` Realtime](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-01-realtime-omnichannel.md), [`CAP-02` Voice/Audio AI](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-02-voice-audio-ai.md), [`CAP-03` Messaging/Triggers](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-03-messaging-triggers.md), [`CAP-04` Ledger/Financial](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-04-ledger-financial.md), [`CAP-05` Document/Media](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-05-document-media-async.md), [`CAP-06` Event-Driven/Outbox/Saga](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-06-event-driven-outbox-saga.md), [`CAP-07` RAG/pgvector/AI](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-07-rag-vector-agent-orchestration.md), [`CAP-08` Workflow/FSM/SLA](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-08-workflow-state-machine-bpm.md), [`CAP-09` Catalog/Inventory/Geo](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-09-catalog-inventory-geo-search.md), [`CAP-10` Analytics/Streams/OLAP](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/capabilities/CAP-10-analytics-cdc-olap-telemetry.md)
   - **Verticais (`verticals/` — 13 nichos):** [`VERT-ComTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-comtech.md), [`VERT-FinTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-fintech.md) *(alias `financas`)*, [`VERT-Saúde`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-saude.md) *(alias `healttech`)*, [`VERT-LegalTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-legaltech.md), [`VERT-AccounTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-accountech.md), [`VERT-EduTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-edutech.md), [`VERT-MarTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-martech.md), [`VERT-CriaTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-criatech.md), [`VERT-Customer`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-customer.md), [`VERT-RetailTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-retailtech.md), [`VERT-LogTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-logtech.md), [`VERT-AutoTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-autotech.md), [`VERT-GovTech`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/architecture/verticals/VERT-govtech.md)

### Para Judith (Router & Quality Guardian)
1. Consulte `patterns/` antes de aprovar qualquer PR ou ida para produção:
   - [`PAT-001`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-001-secomp2026-clean-architecture.md) — Clean Architecture (referência SECOMP2026)
   - [`PAT-002`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-002-monorepo-financas-slo.md) — Monorepo para Esteiras de LPs & Micro SaaS (SLO)
   - [`PAT-003`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-003-seguranca-apis-microservicos-e-gateways.md) — Segurança de APIs, Cross-Sell e Gateways de Pagamento (agnóstico)
   - [`PAT-004`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-004-esteira-smoke-test-para-mvp-factory.md) — Esteira Smoke Test → MVP Extraível (*Product Factory*)
   - [`PAT-005`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-005-multi-tenancy-sso-e-entitlements.md) — Multi-Tenancy, Identidade Unificada (SSO) & Entitlements
   - [`PAT-006`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-006-finops-ia-quotas-e-filas-assincronas.md) — FinOps de IA, Quotas & Filas Assíncronas (*Cost Guardrails*)
   - [`PAT-007`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-007-observabilidade-slos-e-alertas.md) — Observabilidade Padronizada, SLOs & Alertas (*Zero-Blindspot*)
   - [`PAT-008`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-008-ci-cd-golden-pipeline-e-rollback.md) — Infraestrutura Efêmera, CI/CD & Rollback em Massa (*Golden Pipeline*)
   - [`PAT-009`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-009-retencao-onboarding-e-lifecycle.md) — Motor de Retenção, Onboarding *Time-to-Value* & Lifecycle
   - [`PAT-010`](file:///home/rai-moratto/Documents/projetos/software-house/software-house/knowledge/patterns/PAT-010-genai-telemetry-eval-suite.md) — GenAI Telemetry, Eval Suite (`e1..e4`) & Bloqueadores Pré-Produção (`c1`, `v1`, `f1`, `f2`)
2. Garantir que nenhuma credencial `.env` ou artefato de build seja versionado no Git (`git rm --cached .env` e `.gitignore` estrito).
3. Validar que os workflows do GitHub Actions (`.github/workflows/ci-cd.yml`) executam a suíte completa de testes (`npm run test:all`) e não mascaram falhas.

### Para Desenvolvedores (Carol, RJ & Daryl)
1. **Fronteira de Stack & Skills:** Consumir exclusivamente os roteadores correspondentes ao `stack_ref` (`dev/carol-pack`, `dev/rj-pack`, `dev/daryl-pack`) sem misturar Node/TS com Python no mesmo território.
2. **Design System (`@carol`):** Carregar sob demanda apenas o único guia declarado em `knowledge/style-guide/` para o projeto, aplicando Modelo Organismo + Teoria de Sistemas e sessão efêmera sem cookies permanentes.
3. **Segurança de Pipeline:** Credenciais e segredos de ambiente só devem ser consumidos via GitHub Secrets / Secret Manager em tempo de CI/CD e runtime server-side.
