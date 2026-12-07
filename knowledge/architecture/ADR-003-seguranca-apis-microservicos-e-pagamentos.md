# ADR-003: Padrão Global de Segurança de APIs para Micro-Serviços e Gateways de Pagamento

## Status
Aceito (v1.1) — Governança Global da Software House (`@rick`, `@backend`, `@frontend`, `@devops`, `@judith`)

## Contexto
A Software House opera múltiplas verticais de Micro SaaS (**ComTech**, **FinTech** e **Saúde**), cada uma composta por suítes de micro-serviços independentes que compartilham:
1. **Funis de monetização em 3 camadas:** Produto Core + Order Bumps no checkout + Upsell 1-clique (incluindo **cross-sell nativo** entre micro-serviços da mesma vertical);
2. **Transição de Smoke Test para Receita Real via Gateway de Pagamento plugável** (ex.: **Stripe**, **Cakto**, **Kiwify**, **Asaas**, entre outros, conforme a estratégia comercial de cada projeto);
3. **Requisitos regulatórios distintos por vertical:** controle de abuso/custos de telecom e IA (**ComTech**), integridade transacional e trilha de auditoria (**FinTech**), e proteção de dados sensíveis de saúde sob LGPD Art. 11 (**Saúde**).

Sem um contrato global de segurança de APIs agnóstico a provedor, há riscos críticos de:
- Exposição de chaves privadas/secrets de gateways de pagamento no frontend;
- Adulteração de preços (`price tampering`) em checkouts com Order Bump/Upsell;
- Acoplamento rígido a um único provedor de checkout, dificultando migrações ou operação multi-gateway;
- Vazamento cruzado entre clientes (BOLA/IDOR) ou propagação de falhas entre micro-serviços integrados;
- Estouro de faturas em APIs de terceiros (LLM, Voz Neural, WhatsApp, SMS) por ausência de quotas e rate limiting.

---

## Decisão Arquitetural

### 1. Blindagem Agnóstica de Gateways de Pagamento (Adapter + BFF/Proxy & Webhooks)
- **Desacoplamento por `PaymentGatewayAdapter`:** A aplicação nunca acopla regras de negócio diretamente à API de um provedor específico. Cada gateway escolhido no projeto (Stripe, Cakto, Kiwify, etc.) implementa uma interface padronizada (`createCheckoutSession`, `verifyWebhookSignature`, `normalizeEvent`).
- **Zero Credenciais Privadas no Client:** Chaves secretas (`GATEWAY_SECRET_KEY`, `CLIENT_SECRET`, `WEBHOOK_SECRET`) residem **exclusivamente no servidor** (`.env` / Secret Manager). Apenas chaves publicáveis ou IDs públicos de oferta transitam no frontend.
- **Anti-Tampering de Preço:** O frontend envia apenas identificadores públicos (`coreSlug`, `orderBumpIds[]`, `upsellId`). O servidor resolve valores e IDs de oferta no catálogo confiável, ignorando qualquer valor monetário enviado pelo navegador.
- **Escopo PCI-DSS Zero:** Nenhum número de cartão, validade ou CVV transita em claro ou é persistido nos bancos da Software House. Na fase **Smoke Test**, coleta-se apenas preferência de pagamento (`pix` | `credit_card`); em produção, utiliza-se exclusivamente checkout hospedado ou tokenização oficial do provedor escolhido.
- **Webhooks Verificados, Normalizados e Idempotentes:** Todo webhook recebido exige validação criptográfica de assinatura/secret do provedor, tradução para eventos canônicos internos (`payment.approved`, `payment.pending`, `payment.refunded`, `payment.chargeback`) e chave de idempotência (`UNIQUE(provider, event_id)`), com revogação imediata de licença em caso de estorno ou disputa.

### 2. Isolamento de Micro-Serviços, Identidade e Cross-Sell
- **Database/Schema-per-Service + Tenant Isolation:** Cada micro-serviço mantém seu próprio banco ou schema isolado. Toda consulta de negócio filtra obrigatoriamente por `tenant_id` extraído do JWT validado (nunca de parâmetros de rota ou body).
- **JWT de Curta Duração + Entitlements:** Autenticação unificada por vertical emitindo `access_token` curto (≤ 15 min) + `refresh_token` em cookie `HttpOnly; Secure; SameSite=Lax`, carregando `sub`, `tenant_id` e `entitlements[]` (ex.: `servico_a:core`, `servico_a:bump_seats`, `servico_b:upsell`).
- **Comunicação Interna Assinada (Service-to-Service):** Integrações de cross-sell entre micro-serviços utilizam assinatura **HMAC-SHA256 com janela de timestamp (≤ 60s)** ou mTLS em rede privada, bloqueando replay attacks.

### 3. Baseline OWASP API Security Top 10 (Obrigatório em 100% dos Micro-Serviços)
- Validação estrita de payloads com **Pydantic** (`extra="forbid"`) em Python/FastAPI ou **Zod** (`.strict()`) em Node/TypeScript.
- Rate limiting por IP e por `tenant_id` em rotas críticas (auth, checkout, IA, mensageria).
- Criptografia em repouso (**AES-256-GCM / KMS**) para credenciais de terceiros conectadas pelo cliente (WhatsApp, VoIP, Open Finance), nunca expostas em endpoints `GET`.

### 4. Controles Adicionais Obrigatórios por Vertical
- **ComTech:** Hard cap de quotas (minutos de voz, áudios, créditos SMS/RCS) validado atomicamente antes de enfileirar disparos + mecanismo obrigatório de opt-out.
- **FinTech:** Trilha de auditoria imutável (*append-only audit log*), *idempotency keys* em mutações financeiras, RBAC segregando `owner` de `accountant_readonly` e mascaramento de dados fiscais/bancários em logs.
- **Saúde:** Criptografia em trânsito (TLS 1.3) e em repouso de campos sensíveis (LGPD Art. 11), URLs pré-assinadas com expiração ≤ 5 min para áudios/PDFs clínicos e anonimização de PII antes de chamadas a APIs externas de IA.

---

## Consequências
- **Positivas:** Permite plugar ou trocar o provedor de checkout (Stripe, Cakto, Kiwify, etc.) sem alterar regras de negócio nem segurança, elimina risco PCI-DSS, protege a margem contra abuso de APIs pagas e padroniza o cross-sell entre 30+ micro-serviços.
- **Trade-offs:** Exige manter uma camada fina de adaptação (`PaymentGatewayAdapter`) no backend ao sair do modo `smoke_test` e impõe disciplina de testes de segurança (cobertura ≥ 95%) auditados pela `@judith` antes de qualquer merge em `main`.