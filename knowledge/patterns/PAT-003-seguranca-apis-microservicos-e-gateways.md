# PAT-003: Pattern de Segurança de APIs para Micro-Serviços, Cross-Sell e Gateways de Pagamento

## Objetivo
Fornecer o blueprint operacional e verificável para `@rick`, `@backend`, `@frontend`, `@devops` e `@judith` garantirem a segurança das APIs de todos os micro-serviços da Software House (**ComTech**, **FinTech** e **Saúde**), desde a fase de **Smoke Test** até a integração com qualquer **provedor de checkout/pagamento escolhido pelo projeto** (ex.: **Stripe**, **Cakto**, **Kiwify**, **Asaas**) e **Cross-Sell entre serviços**.

---

## 1. Arquitetura de Referência (Camadas de Proteção)

```text
[Browser / LP / App Next.js]
   │  (Apenas IDs públicos de oferta; ZERO secrets; ZERO cartão no Smoke Test)
   ▼
[API Gateway / BFF Server-Side] ──► Rate Limit (IP + tenant_id) + Validação Zod/Pydantic (.strict)
   │
   ├──► [PaymentGatewayAdapter (Server-Only — Stripe / Cakto / Kiwify / etc.)]
   │       ├─ Autenticação server-side via Secret Manager (.env)
   │       ├─ Criação de sessão/cobrança com preços resolvidos no servidor
   │       └─ POST /webhooks/{provider} (validação assinatura + evento canônico + idempotência)
   │
   ├──► [Micro-Serviço A (Core)] ◄── HMAC-SHA256 + Timestamp (≤60s) ──► [Micro-Serviço B (Upsell)]
   │       ├─ JWT curto (≤15m) + entitlements[]
   │       └─ DB/Schema isolado + filtro obrigatório por tenant_id
   │
   └──► [Observabilidade & Audit] ──► Logs sem PII/Tokens + Sentry + Semgrep SAST no CI
```

---

## 2. Matriz de Segurança por Fase de Maturidade

| Camada | Fase 1: Smoke Test *(Zero Backend)* | Fase 2: Produção *(Gateway Plugável + Micro-Serviço)* |
|---|---|---|
| **Frontend (`NEXT_PUBLIC_*`)** | `NEXT_PUBLIC_CHECKOUT_MODE=smoke_test` e apenas IDs públicos de oferta (`offerId`). | Troca flag para o provedor escolhido; chama apenas BFF interno `/api/checkout/*` + SDK/tokenizador oficial do gateway. |
| **Dados de Pagamento** | **Proibido** renderizar inputs de cartão/CVV/CPF; captura apenas preferência (`pix` \| `credit_card`). | Cartão tokenizado direto no provedor (Stripe, Cakto, Kiwify, etc.); servidor manipula apenas tokens e IDs de transação. |
| **Precificação** | Exibição informativa baseada no catálogo estático da LP. | **Server-side authority:** preço e desconto de Order Bump/Upsell resolvidos exclusivamente no servidor. |
| **Webhooks & Licenças** | Simulado em `localStorage` + `console`/`dataLayer` com `sessionOrderId`. | Webhook do provedor validado por assinatura → traduzido para evento canônico + tabela `processed_webhook_events (UNIQUE)` atualizando `entitlements`. |

---

## 3. Contratos Obrigatórios de Implementação

### 3.1 Contrato Agnóstico de Gateway (`PaymentGatewayAdapter`)
Todo provedor plugado no projeto deve traduzir seus eventos proprietários para o conjunto canônico interno antes de acionar regras de domínio:
- `payment.approved` → provisiona/ativa `entitlements` (Core + Order Bumps + Upsell)
- `payment.pending` → registra intenção aguardando compensação (ex.: Pix/Boleto)
- `payment.refunded` / `payment.chargeback` → revoga imediatamente os `entitlements` associados

### 3.2 Autenticação, Autorização e Anti-IDOR (BOLA)
- **JWT Payload Padrão:**
  ```json
  {
    "sub": "usr_01J...",
    "tenant_id": "ten_01J...",
    "role": "owner",
    "entitlements": ["servico_a:core", "servico_a:bump_seats", "servico_b:upsell"],
    "exp": 1764261000
  }
  ```
- **Regra de Query:** Todo repositório/service recebe `tenant_id` do contexto autenticado. Receber `tenant_id` ou `user_id` do body da requisição para autorizar leitura/escrita é **bloqueio automático de PR**.

### 3.3 Comunicação Interna Cross-Sell (HMAC-SHA256)
Headers obrigatórios em chamadas serviço-a-serviço:
- `X-SH-Service`: slug do serviço chamador
- `X-SH-Timestamp`: epoch em segundos (rejeitar se `|now - ts| > 60s`)
- `X-SH-Signature`: `HMAC_SHA256(INTERNAL_SIGNING_KEY, "${timestamp}.${rawBody}")` comparado via *constant-time comparison* (`timingSafeEqual` / `hmac.compare_digest`).

### 3.4 Validação de Entrada & Segredos
- **Python (FastAPI):** `model_config = ConfigDict(extra="forbid")` em todos os modelos Pydantic de entrada.
- **TypeScript (Node/Next):** `.strict()` em todos os schemas Zod.
- **Segredos de Clientes:** Tokens externos (WhatsApp, VoIP, Open Finance) cifrados com **AES-256-GCM** antes de persistir; endpoints `GET` retornam apenas status mascarado (`"connected": true, "last4": "9a2f"`).

---

## 4. Checklist de Compliance por Vertical

### ComTech (Mensageria, Voice AI & Telecom)
- [ ] Hard cap de créditos/minutos verificado em transação atômica antes de disparar voz, SMS/RCS ou LLM.
- [ ] Rate limit por `tenant_id` em endpoints de disparo e IA.
- [ ] Registro obrigatório de opt-out / descadastramento do destinatário.

### FinTech (Conciliação, Cobrança & Fiscal)
- [ ] Tabela `audit_logs` *append-only* registrando ator, `tenant_id`, ação, antes/depois e IP.
- [ ] Header `Idempotency-Key` obrigatório em endpoints de criação de cobrança, split e conciliação.
- [ ] RBAC distinguindo `owner` de `accountant_readonly`.
- [ ] Mascaramento automático de CPF/CNPJ/chaves Pix nos logs de aplicação.

### Saúde (Prontuário, Áudio Clínico & Agendamento — LGPD Art. 11)
- [ ] Criptografia em repouso dos campos clínicos sensíveis e armazenamento de áudios/PDFs em bucket privado.
- [ ] Acesso a mídias exclusivamente via **Signed URLs com TTL ≤ 5 minutos**.
- [ ] Pipeline de anonimização/minimização de PII (nome completo, CPF) antes de enviar transcrições para provedores externos de IA.
- [ ] Política explícita de retenção e exclusão de dados do paciente.

---

## 5. Quality Gate Obrigatório (`@judith` — Critério de Merge Score ≥ 9)

Nenhum PR de micro-serviço ou integração de pagamento pode ser aprovado sem evidência automatizada de:
1. **Teste de Isolamento Multi-Tenant:** Usuário do `tenant A` tentando acessar/editar recurso do `tenant B` recebe `403` ou `404`.
2. **Teste de Webhook do Provedor:** Assinatura inválida retorna `401`; evento duplicado (`(provider, event_id)` repetido) é ignorado sem duplicar créditos/licença; `payment.refunded` / `payment.chargeback` revoga `entitlements`.
3. **Teste Anti-Tampering:** Payload de checkout tentando enviar `price: 0.01` é rejeitado (`422` por schema estrito) ou ignorado em favor do preço server-side.
4. **Varredura de Secrets & SAST:** `Semgrep` + auditoria de consistência (`test:consistency`) confirmando zero secrets hardcoded em `src/`, configurações públicas e workflows.
5. **Cobertura de Testes:** ≥ **95%** em camadas de autenticação, autorização, adapters de pagamento/webhooks e regras críticas de negócio.

