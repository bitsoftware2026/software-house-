---
doc_type: "TASK-PR"
phase: "Fase 4"
owner_agent: "@judith"
vertical: "comtech | fintech | saude"
stack_ref: ".agents/stack/web/node.yaml"
consumes: ["docs/ADR.md", "docs/SDD.md", "docs/ACCEPTANCE-CRITERIA.md"]
handoff_to: "@carol, @rj, @daryl"
acid_status: "DRAFT"
---

# TASK-PR — Roteamento Atômico por Território (Execução Paralela)

## 1. Matriz de Isolamento de Território (Zero Conflito de Merge)
| Task ID | Agente (`R`) | Diretórios Permitidos (RBAC) | Story / BDD Vinculado | Critério de Pronto |
|---|---|---|---|---|
| **T-01** | `@rj` | `backend/**`, `prisma/**`, `tests/**` | US-01.1 | Rotas + testes ≥ 95% + anti-IDOR |
| **T-02** | `@carol` | `frontend/src/**`, `public/**` | US-02.1 | UI + Zod + testes RTL ≥ 95% |
| **T-03** | `@daryl` | `.github/**`, `Dockerfile`, `docs/RUNBOOK.md` | PAT-008 | Golden Pipeline < 5 min + non-root |

## 2. Detalhamento das Tasks
### T-01 (`@rj`) — <Título>
- **Input SDD:**
- **Testes Obrigatórios:** Happy path + edge cases + isolamento `tenant_id` (cobertura `≥ 95%`).

---

## [EXIT GATE ACID]
- [ ] Nenhuma task compartilha escrita nos mesmos diretórios entre `@carol`, `@rj` e `@daryl`.
- [ ] Todas as tasks referenciam `stack_ref` e critérios BDD binários.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF` e `.context.md` atualizado.

