---
name: rj-03-api-design-openapi
description: Padrão Contract-First de Design de APIs REST/OpenAPI 3.0, RFC 9457 Problem Details, paginação por cursor, Idempotency-Key e correlação distribuída (X-Correlation-ID / traceparent) para @rj.
---

# Sub-Skill Core: Design de API & OpenAPI 3.0 (`rj-03-api-design-openapi`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-003` (Segurança de APIs), `ADR-004` (Resiliência & Tracing), `PAT-003`, `PAT-007`, `docs/SDD.md`.
- **Aplica-se a:** `web/node.yaml` (Next.js Route Handlers) e `web/python.yaml` (FastAPI).

## 2. Padrão Canônico de Execução
1. **Contract-First (`docs/SDD.md` como SSoT):**
   - Rotas, métodos, payloads e códigos HTTP espelham 100% o contrato OpenAPI 3.0 do `docs/SDD.md`. Versão sempre prefixada (`/api/v1/...`); *breaking changes* exigem `/api/v2`.
2. **Erros Padronizados (RFC 9457 — Problem Details):**
   - Toda resposta `4xx`/`5xx` retorna `application/problem+json` com `{ type, title, status, detail, instance, correlation_id }` (e `errors[]` em `422`), **nunca** expondo stack trace, SQL ou nomes internos de tabela.
3. **Semântica HTTP, Paginação & Idempotência:**
   - Status corretos: `200` (ok), `201` (criado com `Location`), `202` (enfileirado em worker Redis), `409` (conflito de estado/lock/duplicidade), `422` (validação), `429` (rate limit/quota com `Retry-After`).
   - Listagens usam paginação *cursor/keyset* (`?cursor=<opaque>&limit=20`, com `limit <= 100` validado no schema) retornando `{ data: [], next_cursor, has_more }`.
   - Mutações críticas (pagamentos, reservas, lançamentos, pedidos) exigem header `Idempotency-Key`.
4. **Correlação & Health Endpoints (`PAT-007`):**
   - Propagar `X-Correlation-ID` e W3C `traceparent` em toda resposta e log JSON.
   - Expor `GET /health` (liveness sem dependências) e `GET /ready` (testando conectividade PostgreSQL + Redis com timeout curto `≤ 2s`).

## 3. Anti-Patterns (NUNCA)
- Retornar `200 OK` com `{ "error": true }` no corpo.
- Usar `OFFSET` ilimitado em listagens de alto volume ou aceitar `limit` sem teto máximo.
- Aceitar campos extras silenciosamente (sem `.strict()` / `extra="forbid"`) ou vazar stack traces.

## 4. Gate Determinístico (`@judith`)
- [ ] Schema OpenAPI 3.0 gerado pelo app bate com `docs/SDD.md` (rotas, métodos, códigos e campos).
- [ ] Testes cobrem respostas `400/401/403/404/409/422/429` no formato RFC 9457 com `correlation_id`.
- [ ] `GET /health` retorna `200` e `GET /ready` retorna `503` quando PostgreSQL ou Redis está indisponível.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Endpoint `POST /api/v1/orders` com `Idempotency-Key` e disparo assíncrono.
- **Saída:** Rota validando body estrito + `Idempotency-Key`, gravando pedido + `outbox_events`, retornando `201 Created` (ou resposta original em replay) e `422 application/problem+json` para campos inválidos.

