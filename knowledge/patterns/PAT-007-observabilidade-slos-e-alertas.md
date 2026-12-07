# PAT-007: Observabilidade Padronizada, SLOs & Alertas (*Zero-Blindspot*)

## Objetivo
Garantir visibilidade uniforme sobre 10 a 30+ micro-serviços operando simultaneamente, permitindo diagnosticar incidentes em minutos sem vazar dados sensíveis em logs.

---

## 1. Os 3 Pilares Padronizados por Micro-Serviço

### 1.1 Logs Estruturados (JSON) & Correlação
Todo log emitido em `stdout` segue formato JSON contendo obrigatoriamente:
- `timestamp` (ISO-8601 UTC)
- `level` (`info` | `warn` | `error`)
- `service` (slug do micro-serviço, ex.: `omnidesk`)
- `correlation_id` (propagado via header `X-Correlation-ID` entre frontend, BFF e chamadas cross-sell)
- `tenant_id` (quando autenticado)
- **Regra de Sanitização (Obrigatória):** Redator automático mascarando `password`, `token`, `authorization`, `cpf`, `cnpj`, `credit_card`, `secret` e conteúdo clínico sensível (Saúde).

### 1.2 Healthchecks Padronizados
Todo micro-serviço expõe dois endpoints leves:
- `GET /health` *(Liveness)*: retorna `200 OK` se o processo está de pé (sem consultar banco).
- `GET /ready` *(Readiness)*: valida conectividade real com banco de dados, Redis/fila e dependências críticas; retorna `503` se degradado.

### 1.3 Métricas Técnicas + Métricas de Negócio
- **Técnicas (RED):** Rate (req/s), Errors (% 5xx), Duration (latência P50/P95/P99).
- **Negócio:** Taxa de erro em webhooks de pagamento, jobs na DLQ, custo estimado de IA/telecom por hora e conversões de checkout/upsell.

---

## 2. SLOs Padrão da Software House

| Indicador | Meta Padrão (SLO) | Gatilho de Alerta Crítico |
|---|---|---|
| **Disponibilidade de APIs Core** | ≥ 99,5% mensal | 2 falhas consecutivas em `/ready` |
| **Latência P95 (Endpoints Síncronos)** | ≤ 500 ms | P95 > 1.500 ms por 5 min |
| **Taxa de Erro 5xx** | < 1,0% | > 2,5% em janela de 5 min |
| **Processamento de Webhooks de Pagamento** | 100% sem perda | Qualquer erro 5xx ou item em DLQ de pagamento |

---

## 3. Checklist Pré-Produção (`@devops` & `@judith`)
- [ ] `GET /health` e `GET /ready` implementados e cobertos por testes.
- [ ] `X-Correlation-ID` gerado na borda e propagado em logs e erros.
- [ ] Sentry (ou equivalente) configurado com ambiente (`staging`/`production`) e release tag, filtrando PII (`beforeSend`).
- [ ] Alertas ativos para erro de webhook de pagamento, pico de 5xx e estouro de quota/custo de IA.

