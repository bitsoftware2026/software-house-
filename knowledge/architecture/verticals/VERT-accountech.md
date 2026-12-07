# VERT-ACCOUNTECH: Perfil Arquitetural & Compliance — Vertical AccounTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços para escritórios contábeis, BPO financeiro/fiscal, auditoria tributária, eSocial e fechamento mensal (`OFXMatch Pro`, `SimplesAudit Segregação`, `FolhaAudit eSocial`, `XMLCatcher Guard`, `HonorariosFlow Pro`, `CNDRadar Sentinel`, `BPOFast Closing`, `DRESmart Forecast`, `PixTax Sentinel`, `MigraContábil Bridge`).
- **Slug oficial:** `accountech`

### Arquétipos Técnicos Herdados
- `CAP-04` (Ledger & Cálculo Determinístico) + `CAP-05` (Document/XML Async) + `CAP-06` (Outbox & Saga) + `CAP-08` (Workflow/FSM de Fechamento & SLA) + `CAP-03` (Messaging/Alertas) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical AccounTech

1. **Integridade Fiscal, XML/SPED & Retenção Legal (5 Anos):**
   - Arquivos XML (NF-e/NFS-e/CT-e), OFX, guias, eventos eSocial e `audit_logs` *append-only* são armazenados com integridade verificada (hash SHA-256) e política de retenção mínima de **5 anos** conforme legislação fiscal brasileira.
2. **Multi-Tenancy Hierárquico (Escritório → Empresas Clientes):**
   - Separação obrigatória entre `tenant_id` (escritório contábil) e `client_company_id` (CNPJ atendido), com RBAC granular (`partner_owner`, `accountant_analyst`, `client_portal_readonly`) e zero vazamento cruzado entre CNPJs.
3. **Motor Tributário 100% Determinístico & Zero Credenciais em Claro:**
   - Regras de segregação Simples Nacional, folha/eSocial, cruzamento Pix x NF e DRE usam exclusivamente aritmética exata (`BIGINT`/`DECIMAL`, `CAP-04`). Certificados digitais A1/senhas de prefeituras são cifrados com **AES-256-GCM / KMS** (`ADR-003`) e jamais expostos em respostas `GET` ou logs.
4. **Ecossistema de Cross-Sell Nativo:**
   - Schema canônico de documento fiscal e lançamento contábil conectando `XMLCatcher` + `OFXMatch` → `PixTax Sentinel` / `SimplesAudit` → `BPOFast Closing` → `DRESmart Forecast` e `HonorariosFlow` via eventos assinados (`CAP-06`).

---

## Guardrails & Verificação (`@judith`)
- [ ] Testes negativos comprovam isolamento entre `tenant_id` e entre diferentes `client_company_id` do mesmo escritório.
- [ ] Zero `float` em cálculos fiscais/contábeis; parsers OFX/XML idempotentes por hash do documento.
- [ ] Certificados/tokens fiscais criptografados em repouso (AES-256-GCM) e mascarados em 100% dos logs.

