---
name: ms-security-gateways
description: Skill de utilidade para Segurança de APIs (OWASP), Multi-Tenancy, SSO/Entitlements, Cross-Sell HMAC e PaymentGatewayAdapter agnóstico (Stripe, Cakto, Kiwify, etc.). Mapeia ADR-003, PAT-003 e PAT-005.
---

# Skill: Microservices API Security, Multi-Tenancy & Payment Gateways (`ms-security-gateways`)

## 1. Quando Acionar (Roteamento Papel → Skill)
- **Responsáveis (`R`):** `@rick` (contratos de segurança no `SDD.md`), `@rj` (implementação backend), `@carol` (frontend sem secrets/PII), `@judith` (Quality Gate de segurança).

## 2. Base de Conhecimento Carregada Sob Demanda
1. `knowledge/architecture/ADR-003-seguranca-apis-microservicos-e-pagamentos.md` — Decisão global de segurança agnóstica a provedor.
2. `knowledge/patterns/PAT-003-seguranca-apis-microservicos-e-gateways.md` — Blueprint BFF/Proxy, anti-tampering, webhooks canônicos e checklist OWASP/Vertical.
3. `knowledge/patterns/PAT-005-multi-tenancy-sso-e-entitlements.md` — `tenant_id`, JWT ≤ 15m, `entitlements[]` e revogação imediata.

## 3. Fluxo Lógico (Papel → Skill → Entregável)
1. **Blindar Pagamentos (Agnóstico):** Usar `PaymentGatewayAdapter` server-side traduzindo eventos do provedor escolhido (Stripe, Cakto, Kiwify, Asaas) para `payment.approved`, `payment.pending`, `payment.refunded`, `payment.chargeback`.
2. **Bloquear BOLA/IDOR & Price Tampering:** Extrair `tenant_id` somente do JWT verificado; resolver preços somente no servidor a partir de IDs públicos.
3. **Proteger Cross-Sell:** Assinar chamadas serviço-a-serviço com HMAC-SHA256 + janela de timestamp ≤ 60s.
4. **Aplicar Compliance:** Cifrar credenciais de terceiros com AES-256-GCM; anonimizar PII antes de LLMs externos (Saúde).

## 4. Guardrails ACID (Quality Gate `@judith`)
- **Consistência:** Cobertura ≥ 95% nos módulos de auth, multi-tenancy e webhooks; zero `client_secret` ou JWT em `localStorage`.
- **Durabilidade:** Webhooks gravam `UNIQUE(provider, event_id)` garantindo idempotência absoluta.