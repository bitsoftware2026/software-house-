---
doc_type: "QUALITY-REPORT"
phase: "Fase 6"
owner_agent: "@judith"
vertical: "comtech | fintech | saude"
stack_ref: ".agents/stack/web/node.yaml"
consumes: ["docs/SDD.md", "docs/ACCEPTANCE-CRITERIA.md", "docs/TASK-PR.md", "diff_pr"]
handoff_to: "Merge main | @rick (ESCALATE)"
acid_status: "DRAFT"
---

# QUALITY_REPORT — Auditoria Binária de Quality Gate

## 1. Veredito Final
- **Status:** `APPROVED | NEEDS_REFINEMENT | ESCALATE`
- **Score Ponderado:** `X.X / 10.0` *(Mínimo para aprovação: **9.0**)*
- **Cobertura de Testes:** `XX%` *(Mínimo: **95%**)*

## 2. Avaliação nas 6 Dimensões
| Dimensão | Peso | Nota (0–10) | Evidência |
|---|---|---|---|
| Aderência ao SDD & `stack_ref` | 25% | | |
| Qualidade de Código & Tipagem | 20% | | |
| Segurança OWASP / Multi-Tenancy (`ADR-003`) | 20% | | |
| Testes Automatizados (`≥ 95%`) & BDD | 15% | | |
| Documentação & Observabilidade (`PAT-007`) | 10% | | |
| Performance & FinOps (`PAT-006`) | 10% | | |

## 3. Achados & Correções Obrigatórias *(se `NEEDS_REFINEMENT`)*
| Severidade | Arquivo & Linha | Violação (PAT/ADR) | Correção Exata |
|---|---|---|---|
| Crítica / Alta | `caminho/arquivo:linha` | | |

## 4. Elegibilidade para Promoção a Asset de Treinamento (`knowledge/documents/*/examples/{vertical}/`)
- [ ] `Status == APPROVED` (`Score ≥ 9.0`) e `validate-handoff.mjs --strict-handoff` passou em 100% dos docs do MVP.

---

## [EXIT GATE ACID]
- [ ] Zero falhas críticas de segurança, multi-tenancy ou regressão.
- [ ] Decisão binária emitida com evidência concreta e `.context.md` atualizado.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF`.

