# CAP-03: Arquétipo de Arquitetura — Messaging & Trigger Engine

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Micro-serviços que disparam mensagens automáticas (WhatsApp, SMS, RCS, Instagram DM, E-mail) com base em eventos ou réguas de tempo precisam lidar com **rate limits rígidos de provedores**, **risco de bloqueio de conta/número**, **reentregas duplicadas** e **gestão de opt-out**.

### Micro-Serviços Aplicáveis
- **ComTech:** `FlashRCS / SMS Direto`, `AutoDM Direto`, `AudioInterativo AI`, `ComunidadeSentinel`
- **FinTech:** `CobrançaFlow Inteligente`
- **Saúde:** `NoShowZero`, `PlantãoSwap`

---

## Decisão Arquitetural

1. **Desacoplamento Total por Fila + Scheduler:**
   - Réguas agendadas (ex.: lembrete 24h/2h antes da consulta ou D+3 de boleto vencido) gravam intenções em tabela/fila agendada com `idempotency_key` (`tenant_id + recipient + rule_id + window`), impedindo envio duplicado.
2. **Throttling por Provedor e por Tenant:**
   - Workers respeitam limites de taxa (*token bucket*) por canal/número conectado para evitar banimento de WhatsApp/Instagram ou marcação como spam em SMS/RCS.
3. **Abstração de Canal (`MessagingProviderAdapter`):**
   - Contrato único (`sendText`, `sendTemplate`, `sendAudio`, `parseDeliveryWebhook`) permitindo fallback automático entre canais (ex.: RCS → SMS → Áudio) sem alterar a regra de negócio.
4. **Opt-Out Universal & Janela de Envio:**
   - Verificação obrigatória de lista de bloqueio/opt-out (`suppressions`) e respeitar janela de horário comercial configurável antes de qualquer disparo proativo.

---

## Guardrails & Verificação (`@judith`)
- [ ] Destinatário na tabela `suppressions` (opt-out) nunca recebe novo disparo (`tested`).
- [ ] Reprocessamento do mesmo evento de gatilho não envia mensagem duplicada.
- [ ] Webhooks de status (`sent`, `delivered`, `read`, `failed`) atualizam o estado da mensagem de forma idempotente.

