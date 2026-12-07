---
doc_type: "RUNBOOK"
phase: "Fase 5"
owner_agent: "@daryl"
vertical: "comtech | fintech | saude"
stack_ref: ".agents/stack/web/node.yaml"
consumes: ["docs/ADR.md", "docs/SDD.md", "docs/TASK-PR.md"]
handoff_to: "@judith"
acid_status: "DRAFT"
---

# RUNBOOK — Operação, Deploy, Observabilidade & Rollback (`PAT-007`, `PAT-008`)

## 1. Endpoints & SLOs
- **Liveness:** `GET /health`
- **Readiness:** `GET /ready`
- **SLOs:** Disponibilidade `≥ 99,5%` | Latência P95 `≤ 500ms` | Erros 5xx `< 1%`

## 2. Variáveis de Ambiente Obrigatórias (`.env.example`)
- Validação *fail-fast* no boot; zero secrets versionados no Git; chaves de produção apenas via Secret Manager.

## 3. Procedimento de Deploy & Rollback (< 2 Minutos)
1. **Deploy:** Disparado exclusivamente via merge aprovado em `main` (imagens taggeadas por commit SHA imutável).
2. **Rollback em 1 Clique:** Reverter para SHA anterior; migrações seguem *expand-and-contract* (`PAT-008`).

## 4. Backup & Teste de Restore
- Snapshot diário criptografado + validação periódica de restore em staging.

---

## [EXIT GATE ACID]
- [ ] Golden Pipeline verde (< 5 min) com lint, typecheck, testes ≥ 95% e Semgrep SAST.
- [ ] Container roda como usuário non-root e Sentry filtra PII.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF` e `.context.md` atualizado.

