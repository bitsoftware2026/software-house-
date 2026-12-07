# Biblioteca Oficial de Contratos de Documentação & Assets de Treinamento (`knowledge/documents/`)

Esta pasta centraliza os **12 contratos oficiais de handoff ACID** entre os agentes da Software House e os **assets de treinamento Few-Shot organizados por vertical** (`comtech/`, `fintech/`, `saude/`).

---

## 1. Mapa de Passamento de Bastão (Agente → Template → Próximo Agente)

| Fase | Pasta (`knowledge/documents/`) | Dono (`R`) | Consome de | Entrega para | Skill Principal |
|---|---|---|---|---|---|
| **Fase 0** | `PITCH/` | `@morgan` | Ideia / Founder | `@morgan` (Fase 1) | `1pitch-mvp` (`1.1.*`, `CSD`) |
| **Fase 0** | `DOMINIO/` | `@morgan` | `PITCH.md` | `@rosita`, `@rick` | `1pitch-mvp` (`1.6.3glossario`) |
| **Fase 1** | `PRD/` | `@morgan` | `PITCH.md`, `DOMINIO.md` | `@rosita` | `1pitch-mvp` + `ms-discovery-growth` |
| **Fase 1** | `GROWTH/` | `@morgan` | `PITCH.md`, `PRD.md` | `@rosita` | `1pitch-mvp` (`1.1.4`, `1.5.*`) + `ms-discovery-growth` |
| **Fase 2** | `EPICO/` | `@rosita` | `PRD.md`, `GROWTH.md` | `@rick` | `1pitch-mvp` (`1.4.2epico`) |
| **Fase 2** | `BACKLOG/` | `@rosita` | `EPICO.md`, `PRD.md` | `@rick` | `1pitch-mvp` (`1.2.3`, `1.3.1rice`) |
| **Fase 2** | `ACCEPTANCE-CRITERIA/` | `@rosita` | `BACKLOG.md`, `design.md` | `@rick`, `@judith`, Devs | `1pitch-mvp` (`1.4.1`, `1.6.1`) |
| **Fase 3** | `ADR/` | `@rick` | Fase 2 + `.agents/stack/` | `@judith`, Devs | `ms-architecture-archetypes`, `ms-security-gateways` |
| **Fase 3** | `SDD/` | `@rick` | `ADR.md`, `ACCEPTANCE-CRITERIA.md` | `@judith`, Devs | `ms-architecture-archetypes`, `ms-security-gateways` |
| **Fase 4** | `TASK-PR/` | `@judith` | `ADR.md`, `SDD.md`, BDD | `@carol`, `@rj`, `@daryl` | `ms-architecture-archetypes`, `ms-security-gateways` |
| **Fase 5** | `RUNBOOK/` | `@daryl` | `ADR.md`, `SDD.md`, `TASK-PR.md` | `@judith` (Fase 6) | `ms-scale-ops-finops` (`PAT-007`, `PAT-008`) |
| **Fase 6** | `QUALITY-REPORT/` | `@judith` | Diff PR + `SDD.md` + `PAT-*` | Merge `main` / `@rick` | `ms-security-gateways`, `ms-scale-ops-finops` |

---

## 2. Assets de Treinamento por Vertical (Anti-Contaminação Few-Shot)

Cada uma das 12 pastas segue a estrutura:
```text
knowledge/documents/{TIPO}/
├── TEMPLATE.md                  ← Contrato canônico obrigatório (frontmatter + seções + EXIT GATE ACID)
└── examples/
    ├── comtech/{mvp-slug}.md    ← MVPs ComTech aprovados pela @judith (Score >= 9.0)
    ├── fintech/{mvp-slug}.md    ← MVPs FinTech aprovados pela @judith (Score >= 9.0)
    └── saude/{mvp-slug}.md      ← MVPs Saúde aprovados pela @judith (Score >= 9.0)
```

### Regra de Ouro para Promoção de MVP a Asset de Treinamento
Um documento de `projects/{mvp}/docs/` **só pode ser copiado para `examples/{vertical}/{mvp}.md`** se:
1. Passar no validador determinístico: `node knowledge/documents/validate-handoff.mjs <caminho-do-arquivo.md>`;
2. Estiver com `acid_status: "READY_FOR_HANDOFF"` e **zero** checkboxes `[ ]` pendentes no `[EXIT GATE ACID]`;
3. O MVP tiver obtido **`APPROVED` (`Score ≥ 9.0`)** no `QUALITY_REPORT.md` da `@judith`.

> **Por que isso é obrigatório?** Promover documentos não validados para `examples/` gera **envenenamento de contexto (*Few-Shot Poisoning*)**, propagando erros de arquitetura, segurança ou escopo para todos os próximos MVPs daquela vertical.

