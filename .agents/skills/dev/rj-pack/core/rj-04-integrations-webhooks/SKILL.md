---
name: rj-04-integrations-webhooks
description: Padrão de integrações externas resilientes, PaymentGatewayAdapter agnóstico, verificação HMAC-SHA256 anti-replay, idempotência de webhooks e circuit breaker para @rj.
---

# Sub-Skill Core: Integrações de API & Webhooks (`rj-04-integrations-webhooks`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-003` (`PaymentGatewayAdapter`, HMAC Cross-Sell), `ADR-004` (Timeouts, Retries+Jitter, Circuit Breaker), `CAP-04`, `CAP-06`, `PAT-003`.
- **Aplica-se a:** `web/node.yaml` (`undici`/`fetch` + `crypto.timingSafeEqual`) e `web/python.yaml` (`httpx.AsyncClient` + `hmac.compare_digest`).

## 2. Padrão Canônico de Execução
1. **Desacoplamento via `PaymentGatewayAdapter` (`ADR-003`):**
   - Regra de negócio interage apenas com interface canônica (`createCheckoutSession`, `verifyWebhookSignature`, `normalizeEvent`). Trocar Stripe ↔ Cakto ↔ Kiwify ↔ Asaas altera apenas a classe adaptadora.
   - **Anti-Tampering de Preço:** O backend recebe apenas `core_slug`, `order_bump_ids[]` e `upsell_id`; valores são resolvidos exclusivamente do catálogo server-side.
2. **Receptor de Webhooks Blindado & Idempotente:**
   - Ler o **raw body** antes de fazer parse JSON para validar a assinatura criptográfica com comparação *constant-time* (`timingSafeEqual` / `hmac.compare_digest`). Rejeitar imediatamente com `401` se inválida.
   - Validar janela temporal anti-replay (`≤ 60s` em webhooks internos HMAC / timestamp do provedor).
   - Persistir `UNIQUE(provider, event_id)` em `webhook_events` (ou `processed_events`) na mesma transação ACID; reenvios retornam `200 OK` no-op sem duplicar efeitos.
   - Normalizar para eventos internos canônicos (`payment.approved`, `payment.pending`, `payment.refunded`, `payment.chargeback`) e enfileirar processamento pesado em worker Redis (`200/202` rápido).
3. **Clientes HTTP Externos Resilientes (`ADR-004`):**
   - Toda chamada a API externa (LLM, Gateway, ERP, Telecom, Ads) define **timeout explícito** (connect + read `≤ 5s` em rotas síncronas), **retry apenas em `429/5xx`/rede** com *exponential backoff + jitter* (somente operações idempotentes) e **circuit breaker** compartilhado no Redis.
4. **Comunicação Interna Cross-Sell:**
   - Assinar payloads service-to-service com `X-Signature-256` (HMAC-SHA256 sobre `${timestamp}.${rawBody}`) + `X-Timestamp` (janela `≤ 60s`) + `X-Correlation-ID`.

## 3. Anti-Patterns (NUNCA)
- Acoplar controlador ou regra de domínio diretamente ao SDK/payload proprietário de um gateway.
- Confiar em preço, desconto ou `tenant_id` enviado pelo navegador no checkout.
- Comparar assinatura HMAC com `==` / `===` (vulnerável a timing attack) ou processar webhook pesado de forma síncrona sem idempotência.

## 4. Gate Determinístico (`@judith`)
- [ ] Teste automatizado comprova `401` para assinatura inválida e `401` para timestamp expirado (> 60s).
- [ ] Teste de replay envia o mesmo `(provider, event_id)` 2x e prova que o saldo/entitlement altera apenas 1x.
- [ ] Teste de estorno/chargeback revoga entitlements imediatamente.
- [ ] Cliente externo testado com simulação de timeout/503 validando backoff e abertura de circuit breaker.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Webhook de pagamento com ativação de plano e revogação em chargeback.
- **Saída:** `GatewayAdapter` validando HMAC no raw body, gravando `webhook_events` (`UNIQUE(provider, event_id)`), emitindo evento canônico em `outbox_events` e testes cobrindo `401`, duplicidade e `payment.chargeback`.

