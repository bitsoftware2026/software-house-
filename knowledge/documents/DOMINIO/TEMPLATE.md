---
doc_type: "DOMINIO"
phase: "Fase 0"
owner_agent: "@morgan"
vertical: "comtech | fintech | saude"
consumes: ["docs/PITCH.md"]
handoff_to: "@rosita, @rick"
acid_status: "DRAFT"
---

# DOMINIO — Glossário & Linguagem Ubíqua (`1.6.3glossario`)

## 1. Entidades Centrais do Negócio
| Termo de Negócio (PT-BR) | Entidade Técnica (`snake_case`) | Definição Única (Sem Ambiguidade) |
|---|---|---|
| Ex.: Cliente / Empresa | `tenant` | Fronteira absoluta de isolamento de dados e faturamento. |
| | | |

## 2. Regras de Negócio Imutáveis (Invariantes)
1.
2.

## 3. Estados & Transições Críticas
- **Entidade X:** `draft` → `active` → `canceled`

---

## [EXIT GATE ACID]
- [ ] Todos os termos de negócio possuem nome técnico `snake_case` único para o `@rick` usar no `SDD.md`.
- [ ] Zero sinônimos ambíguos para a mesma entidade.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF` e `.context.md` atualizado.

