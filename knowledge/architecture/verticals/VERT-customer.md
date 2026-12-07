# VERT-CUSTOMER: Perfil Arquitetural & Compliance — Vertical Customer (CX & CS)

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de Customer Success, experiência do cliente, prevenção de churn, análise de sentimento, SLA, NPS e QBRs executivos (`ChurnRadar AI`, `SentimentFlow CX`, `NPS Recovery Loop`, `OnboardingPilot AI`, `TicketRecap Brief`, `QBR Automator Pro`, `ExpansionSignals AI`, `SLASentinel Guard`, `FeatureMatrix Loop`, `ClientBenchmark 360`).
- **Slug oficial:** `customer`

### Arquétipos Técnicos Herdados
- `CAP-01` (Realtime & Omnichannel) + `CAP-03` (Messaging & Triggers) + `CAP-07` (RAG de Suporte `pgvector`) + `CAP-08` (Workflow/SLA & Escalonamento) + `CAP-10` (Health Score, Coortes & OLAP) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical Customer

1. **SLA Determinístico & Alertas Proativos de Risco:**
   - Regras de SLA de atendimento (`SLASentinel`), detecção de detratores (`NPS Recovery`) e gatilhos de churn (`ChurnRadar`) rodam sobre timers no **Redis** (`CAP-08`) e regras versionadas no PostgreSQL, garantindo escalonamento sem atrasos e zero alerta duplicado.
2. **Privacidade em Conversas de Suporte & Benchmarks Anonimizados:**
   - Tickets e transcrições (`TicketRecap`, `SentimentFlow`) mascaram PII/dados de cartão antes da análise por IA.
   - Relatórios comparativos entre empresas (`ClientBenchmark 360`) agregam exclusivamente métricas anonimizadas (`k-anonymity`), proibindo a exposição de dados individuais de um tenant para outro.
3. **Health Score & Sinais de Expansão Desacoplados do OLTP:**
   - Cálculo de Health Score, tendências de sentimento e `ExpansionSignals` consome eventos via **Redis Streams** e *Materialized Views* no PostgreSQL (`CAP-10`), mantendo dashboards responsivos sem impactar filas de atendimento ao vivo.
4. **Ecossistema de Cross-Sell Nativo:**
   - Perfil 360 da conta cliente conectando `SentimentFlow` + `TicketRecap` + `SLASentinel` → `ChurnRadar` / `NPS Recovery`, `OnboardingPilot` → `ExpansionSignals` → `QBR Automator` e `FeatureMatrix`.

---

## Guardrails & Verificação (`@judith`)
- [ ] Testes comprovam que benchmarks e agregações jamais vazam dados identificáveis entre tenants.
- [ ] Webhooks de helpdesk/CRM são verificados por assinatura, idempotentes e processados via worker Redis.
- [ ] Timers de SLA disparam exatamente uma vez e são cancelados quando o ticket é resolvido (`CAP-08`).

