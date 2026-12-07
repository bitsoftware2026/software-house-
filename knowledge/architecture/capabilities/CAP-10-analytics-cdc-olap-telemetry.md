# CAP-10: Arquétipo de Arquitetura — Analytics, Event Ingestion & OLAP Isolation

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Dashboards de atribuição, funis de conversão, Health Score, métricas de campanhas e relatórios gerenciais executam agregações pesadas (`GROUP BY`, janelas temporais, joins extensos). Rodar ingestão de eventos de alta frequência e consultas analíticas diretamente sobre as tabelas transacionais (OLTP) degrada o checkout e a API principal.

### Micro-Serviços Aplicáveis
- **MarTech & CriaTech:** atribuição multi-touch (UTM/Ads), performance de campanhas e telemetria de conteúdo
- **Customer & RetailTech:** Health Score, NPS/CSAT, análise de churn, coortes e BI de vendas

---

## Decisão Arquitetural (PostgreSQL Particionado + Redis Streams)

1. **Ingestão Bufferizada via Redis Streams (Zero Travamento na API):**
   - Endpoints de coleta de telemetria validam schema estrito (Zod/Pydantic), rejeitam PII indevida e enfileiram em **Redis Streams** respondendo `202 Accepted` em `< 50ms`.
   - Workers gravam em lote (*batch insert*) no PostgreSQL, reduzindo IOPS e pressão de conexões.
2. **Isolamento Analítico no PostgreSQL (Particionamento + Rollups):**
   - Eventos brutos vão para tabelas particionadas por período (`event_logs_YYYY_MM`) com `tenant_id` indexado e política de retenção/expurgo automatizada.
   - Painéis e KPIs leem exclusivamente de tabelas de agregação horária/diária ou `MATERIALIZED VIEW` atualizadas de forma assíncrona (`REFRESH MATERIALIZED VIEW CONCURRENTLY`), com cache de leitura no Redis (TTL configurável).
3. **Exportações & Relatórios Pesados Assíncronos:**
   - Geração de relatórios CSV/XLSX/PDF acima de limites rápidos roda em worker Redis dedicado, grava o arquivo em storage privado e entrega via **Presigned URL** de expiração curta (`CAP-05`, ≤ 5 min).
4. **Privacidade & Governança de Dados (LGPD):**
   - Eventos analíticos operam com IDs pseudonimizados (`session_id`, `account_hash`, `tenant_id`), jamais persistindo dados pessoais sensíveis em claro em payloads de telemetria.

---

## Guardrails & Verificação (`@judith`)
- [ ] Endpoint de ingestão valida payload estrito, mascara/bloqueia PII e grava em lote via Redis Streams sem travar OLTP.
- [ ] Consultas de dashboard não executam *full table scan* em tabelas transacionais críticas; usam rollups/materialized views + cache Redis.
- [ ] Exportações pesadas são assíncronas e entregues com URL pré-assinada autenticada por `tenant_id`.
- [ ] Política de retenção/particionamento documentada em `docs/ADR.md` e `docs/RUNBOOK.md`.

