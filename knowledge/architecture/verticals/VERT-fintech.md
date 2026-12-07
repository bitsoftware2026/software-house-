# VERT-FINTECH: Perfil Arquitetural & Compliance — Vertical FinTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de gestão financeira PME, conciliação bancária, cobrança ativa, previsão de caixa, auditoria de taxas, split, emissão fiscal e anti-chargeback (`ConciliaPro`, `CobrançaFlow`, `RunwayPredict`, `TaxasGuard`, `SplitAuto`, `NotaFast`, `ChargebackShield`, `RecurrenceMatrix`, `ComprovanteOCR`, `AntecipaFlex`).
- **Slug oficial:** `fintech` *(alias em `projects/landpage/`: `financas`)*

### Arquétipos Técnicos Herdados
- `CAP-04` (Ledger & Financial Engine) + `CAP-06` (Outbox & Saga) + `CAP-03` (Messaging & Triggers) + `CAP-05` (Document/OCR Async) + `ADR-003` (Segurança Global) + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical FinTech

1. **Integridade Contábil & Retenção Fiscal (5 Anos):**
   - Documentos fiscais (XML/PDF de NFS-e), comprovantes conciliados e trilhas de auditoria (`audit_logs` *append-only*) seguem política de retenção mínima de **5 anos** conforme legislação tributária brasileira.
2. **Segregação de Papéis (RBAC Financeiro):**
   - Todo micro-serviço FinTech distingue no mínimo `owner` (altera configurações bancárias/fiscais), `operator` (opera rotina diária) e `accountant_readonly` (acesso somente-leitura para exportação contábil).
3. **Zero Armazenamento de Senhas Bancárias:**
   - Integrações bancárias/Open Finance ou adquirentes ocorrem exclusivamente via **OAuth / tokens oficiais cifrados em AES-256-GCM** ou importação segura de arquivos OFX/CSV/PDF, jamais solicitando senha de internet banking.
4. **Ecossistema de Cross-Sell Nativo:**
   - Schema canônico de transação financeira compartilhado entre os serviços da vertical para permitir fluxo automático `ConciliaPro` → `RunwayPredict`, `RecurrenceMatrix` → `CobrançaFlow`/`ChargebackShield` e `ComprovanteOCR` → `ConciliaPro`.

