---
doc_type: "SDD"
phase: "Fase 3"
owner_agent: "@rick"
vertical: "comtech | fintech | saude"
stack_ref: ".agents/stack/web/node.yaml"
consumes: ["docs/ADR.md", "docs/DOMINIO.md", "docs/ACCEPTANCE-CRITERIA.md"]
handoff_to: "@judith"
acid_status: "DRAFT"
---

# SDD — Spec-Driven Development (Única Fonte da Verdade / SSoT)

## 1. Modelo de Dados (`snake_case` + Multi-Tenancy `PAT-005`)
- Todas as tabelas de negócio possuem `id` (UUIDv7/ULID), `tenant_id NOT NULL` indexado, `created_at`, `updated_at`.
- Valores monetários exclusivamente em `BIGINT` (centavos) ou `DECIMAL` (zero `float`).

## 2. Contratos de Validação Estrita
- **Backend (`Pydantic extra="forbid"` ou `Zod .strict()`):**
- **Frontend (`Zod .strict()` sincronizado via OpenAPI 3.0):**

## 3. Contratos de API (OpenAPI 3.0)
| Método | Rota | Auth / Entitlement | Request Schema | Response / Erros |
|---|---|---|---|---|
| `GET` | `/health` | Público | — | `200 OK` |
| `GET` | `/ready` | Público | — | `200 OK` / `503` |
| `POST` | `/api/v1/...` | JWT (`tenant_id`) | `CreateXSchema` | `201`, `400`, `401`, `403`, `422` |

## 4. Segurança, Gateway Agnóstico & Cross-Sell (`ADR-003` / `PAT-003`)
- **PaymentGatewayAdapter:** eventos canônicos `payment.approved`, `payment.pending`, `payment.refunded`, `payment.chargeback` com `UNIQUE(provider, event_id)`.
- **Cross-Sell Interno:** HMAC-SHA256 com timestamp `≤ 60s`.

---

## [EXIT GATE ACID]
- [ ] Nomes de entidades batem 100% com `docs/DOMINIO.md` e `snake_case`.
- [ ] Todos os endpoints possuem schema estrito, proteção BOLA/IDOR (`tenant_id` do JWT) e códigos HTTP semânticos.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF` e `.context.md` atualizado.

