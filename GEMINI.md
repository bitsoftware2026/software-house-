# Software House — Mapa do Domínio (Antigravity CLI)

Repositório de governança da Software House virtual (modelo `Role → Skill → Task` com RBAC, RACI e handoff ACID). O contrato completo está em `knowledge/MASTER_CONTRACT.md` e as regras globais em `.agents/rules/software-house-rules.md`.

## Estrutura do Ecossistema
- `GEMINI.md` — Mapa de entrada e ponteiro para skills (este arquivo).
- `.agents/agents/` — Contratos RBAC/RACI dos 7 especialistas (`@morgan`, `@rosita`, `@rick`, `@judith`, `@carol`, `@rj`, `@daryl`) + `@marco`.
- `.agents/rules/` — Governança global (`software-house-rules.md`, `.claude-rules.json`).
- `.agents/skills/` — Skills modulares carregadas sob demanda (progressive disclosure).
- `.agents/{graphs,squads,stack,telemetry,plugins,workflows}/` — Contratos YAML determinísticos, Stack Binding e schemas de handoff.
- `control-plane/` — Runner determinístico (`runner.py`), probes, digest semanal e validadores pré-produção (`c1`, `v1`, `f1`, `f2`, `v2`).
- `evals/software-house/` — Golden Dataset (`e1`/`e2`) e Adversarial Smoke (`e3`).
- `knowledge/` — Memória arquitetural (`MASTER_CONTRACT.md`, `ADR-002..004`, `CAP-01..10`, `VERT-*`, `PAT-001..010`).
- `projects/` — Smoke tests (`landpage/{vertical}/`) e micro-serviços isolados (`projects/{slug}/`).

## Fluxo de Fases (0 → 6 + Pós-MVP)
- **Fases 0–2 (Discovery & BDD):** `@morgan` → `@rosita` (`docs/PITCH.md`, `PRD.md`, `GROWTH.md`, `EPICO.md`, `BACKLOG.md`, `ACCEPTANCE-CRITERIA.md`).
- **Fases 3–4 (Arquitetura & Roteamento):** `@rick` → `@judith` (`docs/ADR.md` com `stack_ref`, `SDD.md`, `TASK-PR.md`).
- **Fases 5–6 (Execução & Quality Gate):** `@carol`, `@rj`, `@daryl` → `@judith` (cobertura `≥ 95%`, `Score ≥ 9.0`, `c1/v1/f1/f2/v2`, Eval `e1..e4`).
- **Pós-MVP (Estabilidade & Delta):** `@rick`, `@judith`, `@rosita` (`nova-feature.graph.yaml`, revisão semanal de 30 traces).

## Ponteiro de Skills (`.agents/skills/`)
- `1pitch-mvp` — Discovery "Do Zero ao MVP" (16 micro-skills: `@morgan`, `@rosita`).
- `2pitch-mvp` — Estabilidade e maturidade Pós-MVP (`SDCA`, `Ishikawa`, `PDCA`, `5W2H`, `CMMI`).
- `desenvolvimento/ms-discovery-growth` — Smoke Test Factory (`PAT-004`), Retenção (`PAT-009`), SLO (`ADR-002`).
- `desenvolvimento/ms-architecture-archetypes` — 80% `CAP-01..10` + 20% `VERT-*` sobre PostgreSQL + Redis (`ADR-004`).
- `desenvolvimento/ms-security-gateways` — OWASP, Multi-Tenancy/RLS e `PaymentGatewayAdapter` (`ADR-003`, `PAT-003`, `PAT-005`).
- `desenvolvimento/ms-scale-ops-finops` — FinOps/Quotas, OTel, CI/CD e GenAI Telemetry (`PAT-006..010`).
- `dev/{carol-pack,rj-pack,daryl-pack}` — Packs técnicos por `stack_ref` (`core/` + `node/` ou `python/`).
- `content-production-flow` & `openrouter-orchestrator` — Esteira de produção de conteúdo e roteamento OpenRouter.

## Validação Rápida (Control Plane)
- `python3 control-plane/validators/run_preprod_gates.py` — Valida bloqueadores `c1`, `v1`, `f1`, `f2`, `v2`.
- `python3 control-plane/validators/check_eval_datasets.py` — Valida Eval Suite `e1..e3`.
- `python3 -m unittest discover -s control-plane -v` (ou `pytest control-plane/`) — Suíte determinística completa.
