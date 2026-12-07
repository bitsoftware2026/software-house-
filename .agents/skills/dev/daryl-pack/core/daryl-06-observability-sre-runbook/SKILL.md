---
name: daryl-06-observability-sre-runbook
description: Observabilidade padronizada (OpenTelemetry traceparent, logs JSON sem PII, Sentry), endpoints /health e /ready, SLIs/SLOs, alertas acionáveis (5xx, webhooks, Outbox/DLQ, quotas FinOps) e docs/RUNBOOK.md ACID para @daryl.
---

# Sub-Skill Core: Observability, SRE & Runbook (`daryl-06-observability-sre-runbook`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-004` (Distributed Tracing), `PAT-006` (Alertas FinOps/DLQ), `PAT-007` (Observabilidade Zero-Blindspot & SLOs), `PAT-008` (Rollback & Restore), `knowledge/documents/RUNBOOK/TEMPLATE.md`.
- **Aplica-se a:** 100% dos micro-serviços em produção.

## 2. Padrão Canônico de Execução
1. **Tríade de Telemetria Sanitizada (Zero PII):**
   - **Logs Estruturados JSON (`stdout`):** campos obrigatórios `timestamp`, `level`, `service`, `env`, `correlation_id`, `trace_id`, `tenant_id`, `message`, `duration_ms`. Redator automático mascarando `password`, `token`, `secret`, `authorization`, `cookie`, `cpf`, `card`.
   - **Distributed Tracing (`OpenTelemetry`):** propagar W3C `traceparent` + `X-Correlation-ID` desde o Reverse Proxy → API HTTP → PostgreSQL → Redis/Workers (`BullMQ`/`ARQ`).
   - **Error Tracking (`Sentry`):** captura de exceções não tratadas em API e Workers com `sendDefaultPii: false` / `beforeSend` scrubber ativo e release vinculada ao `sha-<commit>`.
2. **Health Probes Reais (`/health` vs. `/ready`):**
   - `GET /health` (*Liveness*): responde `200` rápido se o processo está vivo (usado para restart de container travado).
   - `GET /ready` (*Readiness*): executa `SELECT 1` no PostgreSQL e `PING` no Redis com timeout `≤ 2s`; se qualquer um falhar, retorna `503 Service Unavailable` retirando a réplica do balanceador sem derrubar todo o cluster.
3. **SLIs, SLOs & Alertas Acionáveis (`PAT-006` / `PAT-007`):**
   - **SLOs mínimos:** Disponibilidade mensal `≥ 99.5%`, Latência síncrona P95 `< 300ms`, Taxa de erro `5xx < 1%`.
   - **5 Alertas Obrigatórios:** (1) `5xx > 1%` por 5 min; (2) falha de assinatura/processamento em webhooks de pagamento; (3) crescimento anormal na **DLQ** ou atraso em `outbox_events` (`> 60s`); (4) pool PostgreSQL ou memória Redis `> 80%`; (5) consumo de quota IA/telecom atingindo `80%` e `100%` do teto FinOps (`PAT-006`).
4. **Contrato ACID de `docs/RUNBOOK.md`:**
   - Redigir `docs/RUNBOOK.md` preenchendo 100% do `knowledge/documents/RUNBOOK/TEMPLATE.md` (`acid_status: "READY_FOR_HANDOFF"`), contendo comandos copiáveis e testáveis para: **Deploy**, **Rollback em 1 clique (< 2 min)**, **Inspeção e Replay seguro de DLQ**, **Rotação de Secrets** e **Restore de Backup PostgreSQL**.

## 3. Anti-Patterns (NUNCA)
- Usar `/health` fazendo query pesada ou chamada a API externa de terceiros (causa *cascading restart* quando terceiro oscila).
- Enviar body completo de requisição ou headers `Authorization`/`Cookie` ao Sentry ou logs em claro.
- Criar alertas ruidosos sem playbook de ação correspondente no `docs/RUNBOOK.md`.

## 4. Gate Determinístico (`@judith`)
- [ ] `GET /ready` retorna `200` com PostgreSQL + Redis saudáveis e `503` quando qualquer um está inacessível.
- [ ] Config do Sentry/logger possui scrubbing explícito de PII/secrets e vínculo de `release` com o SHA do commit.
- [ ] `docs/RUNBOOK.md` passa na validação `node knowledge/documents/validate-handoff.mjs` com todos os gates marcados.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Configurar observabilidade e `RUNBOOK.md` para serviço com webhooks e fila Redis.
- **Saída:** Healthcheck Docker apontando `/health`, upstream proxy validando `/ready`, Sentry configurado com `before_send` removendo headers sensíveis, regras de alerta para `dlq_depth > 0` e `docs/RUNBOOK.md` completo com procedimentos de rollback por SHA, replay de DLQ e restore `pg_restore`.

