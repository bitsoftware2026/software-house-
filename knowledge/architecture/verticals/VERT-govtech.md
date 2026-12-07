# VERT-GOVTECH: Perfil Arquitetural & Compliance — Vertical GovTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços para gestão pública, inteligência e compliance em licitações (Lei 14.133/2021), monitoramento de diários oficiais, protocolos administrativos, ouvidoria/e-SIC e portais de transparência (LAI).
- **Slug oficial:** `govtech`

### Arquétipos Técnicos Herdados
- `CAP-08` (Workflow/FSM de Tramitação, Alçadas & Prazos) + `CAP-07` (RAG Multi-Tenant sobre Editais/Leis `pgvector`) + `CAP-05` (Documentos/Editais Async) + `CAP-06` (Outbox & Auditoria de Eventos) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical GovTech

1. **Conformidade Legal (Lei 14.133, LAI & LGPD) e Trilha Imutável:**
   - Todo ato administrativo, parecer, despacho, alteração de edital ou consulta de processo grava trilha *append-only* (`audit_logs` + `workflow_transitions`) no PostgreSQL com `actor_id`, perfil RBAC, timestamp sincronizado e hash de integridade — **proibido `DELETE` físico** em registros oficiais.
2. **Isolamento Rigoroso por Ente Público (`tenant_id`) & Alçadas RBAC:**
   - Cada prefeitura, autarquia ou licitante opera sob `tenant_id` estrito com segregação de funções obrigatória (ex.: `requisitante`, `pregoeiro`, `juridico`, `controladoria`, `cidadao_publico`) e suporte a autenticação federada / assinatura digital (Gov.br / ICP-Brasil via adapter desacoplado).
3. **IA Auditável em Editais & Diários Oficiais (`CAP-07`):**
   - Análises de editais, termos de referência e diários oficiais exigem *citation grounding* (página, item do edital, artigo da Lei 14.133) e aprovação humana formal antes de qualquer publicação ou impugnação.
4. **Acessibilidade Obrigatória (WCAG 2.1 AA / eMAG) & Retenção Documental:**
   - Portais voltados ao cidadão atendem contraste, navegação por teclado e leitores de tela (`@carol`), combinando dados abertos (LAI) com mascaramento automático de dados pessoais de cidadãos (CPF/endereço/saúde sob LGPD).

---

## Guardrails & Verificação (`@judith`)
- [ ] Zero exclusão física em entidades administrativas/licitatórias; 100% das transições registradas em `workflow_transitions` + `audit_logs`.
- [ ] Testes RBAC comprovam segregação de alçadas (quem requisita não homologa sozinho) e isolamento total entre entes (`tenant_id`).
- [ ] Portais públicos passam validação de acessibilidade básica e não vazam PII de cidadãos em endpoints abertos.

