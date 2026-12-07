---
doc_type: "ADR"
phase: "Fase 3"
owner_agent: "@rick"
vertical: "comtech | fintech | saude"
stack_ref: ".agents/stack/web/node.yaml"
consumes: ["docs/EPICO.md", "docs/BACKLOG.md", "docs/ACCEPTANCE-CRITERIA.md"]
handoff_to: "@judith"
acid_status: "DRAFT"
---

# ADR — Architecture Decision Record do Projeto

## 1. Herança Oficial da Software House (Modelo 80/20)
- **Stack Binding (`stack_ref`):** *(Monostack ou Multi-Stack `backend` + `frontend` + `contract_bridge: OpenAPI 3.0`)*
- **ADR Global Herdado:** `ADR-003` (Segurança de APIs & Gateways de Pagamento agnósticos)
- **Capacidades Herdadas (80%):** `CAP-0X`, `CAP-0Y`
- **Perfil de Vertical Herdado (20%):** `VERT-comtech | VERT-fintech | VERT-saude`
- **Patterns Obrigatórios:** `PAT-003`, `PAT-005`, `PAT-006`, `PAT-007`, `PAT-008`, `PAT-009`

## 2. Decisões Específicas do Micro-Serviço
### ADR-P01: <Título da Decisão>
- **Contexto:**
- **Decisão:**
- **Trade-offs & Mitigação:**

## 3. Metas de Performance & FinOps
- **Latência P95 Síncrona:** `< 300ms`
- **Quotas / Hard Caps (`PAT-006`):**

---

## [EXIT GATE ACID]
- [ ] `stack_ref` declarado apontando para perfil(is) puro(s) em `.agents/stack/`.
- [ ] `ADR-003`, `CAP-*` e `VERT-*` explicitamente herdados.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF` e `.context.md` atualizado.

