---
doc_type: "GROWTH"
phase: "Fase 1"
owner_agent: "@morgan"
vertical: "comtech | fintech | saude"
consumes: ["docs/PITCH.md", "docs/PRD.md"]
handoff_to: "@rosita"
acid_status: "DRAFT"
---

# GROWTH — Unit Economics, Monetização & Smoke Test (`PAT-004`, `PAT-009`)

## 1. North Star Metric & Árvore de Métricas (`1.5.1norte-estrela`, `1.5.2arvore`)
- **North Star (Smoke Test):** ARPL (*Average Revenue Potential per Lead*)
- **North Star (Produção):**

## 2. Unit Economics (`1.1.4contabilidade`)
| Métrica | Meta Base | Meta Otimizada (com Bump + Upsell) |
|---|---|---|
| Ticket Core | R$ /mês | R$ /mês |
| CAC Alvo | R$ | R$ |
| Payback CAC | meses | meses |
| Churn Mensal | % | % |
| LTV : CAC | ≥ 3:1 | ≥ 5:1 |

## 3. Monetização em 3 Camadas (Agnóstica a Gateway — `ADR-003`)
- **Core Offer:**
- **Order Bump 1 (20%–35% do core — Ativação/Setup):**
- **Order Bump 2 (Capacidade/Proteção):**
- **Upsell 1-Clique (Expansão ou Cross-Sell da Vertical):**

## 4. Gates Binários de Smoke Test (`PAT-004`) & Lifecycle (`PAT-009`)
- **Metas GO:** LP→Checkout `≥ 8%` | Core `≥ 25%` | Order Bump `≥ 15%` | Upsell `≥ 12%`.
- **Eventos Lifecycle:** `account_created`, `first_setup_completed`, `aha_moment_reached`, `habit_formed`.

---

## [EXIT GATE ACID]
- [ ] North Star Metric e Unit Economics (`LTV:CAC ≥ 3:1`) preenchidos.
- [ ] Critérios Go/No-Go do Smoke Test definidos antes de qualquer backend.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF` e `.context.md` atualizado.

