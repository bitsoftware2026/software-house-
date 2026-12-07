# VERT-LEGALTECH: Perfil Arquitetural & Compliance — Vertical LegalTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços jurídicos, auditoria de contratos, prazos processuais, cálculos periciais/trabalhistas e sanitização LGPD (`BloqueioZero`, `AcordoCLT Express`, `ClausulaSafe AI`, `RadarProcesso Realtime`, `TriagemJurídica Bot`, `RecursoMulta Pro`, `AuditaTarifa Legal`, `AnonimizaDados LGPD`, `CalculaPensão Pericial`, `DecisaoRadar Analytics`).
- **Slug oficial:** `legaltech`

### Arquétipos Técnicos Herdados
- `CAP-05` (Document/OCR Async) + `CAP-07` (RAG Multi-Tenant `pgvector`) + `CAP-08` (Workflow/FSM & Prazos SLA) + `CAP-04` (Cálculos Determinísticos) + `ADR-003` (Segurança Global) + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical LegalTech

1. **Sigilo Profissional (OAB) & Cadeia de Custódia Documental:**
   - Autos, peças, contratos e PDFs ficam em storage privado por `tenant_id` (acesso exclusivo via Presigned URL ≤ 5 min) com hash SHA-256 de integridade e trilha de auditoria *append-only* (`audit_logs`) no PostgreSQL.
2. **Zero Alucinação Jurídica (*Citation Grounding* Obrigatório):**
   - Toda resposta assistida por IA (`ClausulaSafe`, `DecisaoRadar`, `RecursoMulta`) exige citação verificável de cláusula, artigo ou precedente indexado em `pgvector` (`CAP-07`) e revisão explícita do advogado (OAB) antes do protocolo — proibida invenção de jurisprudência.
3. **Motor Determinístico para Prazos Fatais & Cálculos Judiciais:**
   - Contagem de prazos processuais (dias úteis, feriados forenses, DJE/PJe) e liquidações (`AcordoCLT`, `CalculaPensão`, `AuditaTarifa`) rodam 100% em código determinístico (`BIGINT`/`DECIMAL`, `CAP-04`) com timers de alerta SLA redundantes no Redis (`CAP-08`) — nunca delegados a LLM.
4. **Sanitização LGPD & Ecossistema de Cross-Sell Nativo:**
   - Anonimização/mascaramento de CPF, RG, dados de menores e segredo de justiça antes de chamadas externas a IA, com cross-sell HMAC (`ADR-003`) conectando `AnonimizaDados` → `ClausulaSafe`, `RadarProcesso` → `DecisaoRadar` e `TriagemJurídica` → `BloqueioZero`/`AcordoCLT`.

---

## Guardrails & Verificação (`@judith`)
- [ ] Isolamento estrito por `tenant_id` validado em queries SQL e vetoriais `pgvector` (zero vazamento entre escritórios).
- [ ] Cálculos financeiros/trabalhistas e prazos processuais testados sem `float` e sem dependência de LLM.
- [ ] PII sensível mascarada antes de envio a provedores externos de IA e ausente em logs JSON.

