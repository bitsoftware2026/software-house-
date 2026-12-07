# VERT-LOGTECH: Perfil Arquitetural & Compliance — Vertical LogTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de logística, gestão de entregas (última milha e carga fracionada), roteirização, rastreamento geoespacial de frotas, ocorrências de transporte, comprovante digital de entrega (POD) e documentos fiscais (CT-e/MDF-e).
- **Slug oficial:** `logtech`

### Arquétipos Técnicos Herdados
- `CAP-09` (Geoespacial `PostGIS` & Busca) + `CAP-08` (Workflow/FSM de Entrega & SLA) + `CAP-06` (Outbox & Eventos de Rastreio) + `CAP-05` (POD Fotográfico/XML Async) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical LogTech

1. **Telemetria Geoespacial Nativa em `PostGIS` + Buffer Redis:**
   - Posições GPS, geocercas e cálculos de distância/ETA utilizam **PostGIS** (`GEOGRAPHY(Point, 4326)` + índice **GiST**, `CAP-09`), com ingestão de pings em alta frequência bufferizada via **Redis Streams** (`CAP-10`) e cache da última posição por veículo/tenant.
2. **Reconciliação Offline-First & Idempotência de Campo:**
   - Entregadores/motoristas operam frequentemente em zonas sem sinal; mutações enviadas pelo app mobile (baixa de entrega, ocorrência, foto POD) exigem `Idempotency-Key` e `client_timestamp`, reconciliando eventos fora de ordem sem duplicar entregas.
3. **Comprovante de Entrega (POD) Auditável & Documentos Fiscais:**
   - Fotos de canhoto, assinatura digital e coordenadas geográficas são gravadas via Presigned URL (`CAP-05`) com hash SHA-256, timestamp e vínculo imutável à transição `delivered` na máquina de estados (`CAP-08`). XMLs de CT-e/MDF-e seguem retenção fiscal de 5 anos.
4. **Privacidade do Destinatário & Cross-Sell Nativo:**
   - Links públicos de rastreamento usam tokens opacos não-enumeráveis e ocultam endereço completo/CPF/telefone do destinatário (LGPD). Integra nativamente via eventos HMAC com `VERT-retailtech` (expedição), `VERT-comtech` (avisos WhatsApp/SMS) e `VERT-autotech` (manutenção da frota).

---

## Guardrails & Verificação (`@judith`)
- [ ] Consultas geoespaciais (`PostGIS`) filtram obrigatoriamente por `tenant_id` e utilizam índice GiST.
- [ ] Reenvio offline duplicado de baixa de entrega ou POD é tratado de forma idempotente sem quebrar a FSM (`CAP-08`).
- [ ] Links públicos de rastreio não expõem PII do destinatário e possuem rate limit no Redis.

