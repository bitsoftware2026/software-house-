# CAP-06: Arquétipo de Arquitetura — Event-Driven, Outbox & Saga

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Fluxos distribuídos que envolvem múltiplas etapas ou múltiplos micro-serviços (ex.: pedido → pagamento → emissão fiscal → logística/cross-sell) sofrem com o problema de **dual-write**: gravar no banco e publicar na fila separadamente causa perda silenciosa de eventos ou estados inconsistentes quando um dos passos falha.

### Micro-Serviços Aplicáveis
- **RetailTech:** pedidos, reserva de estoque, emissão de NF-e e sincronização ERP/Marketplace
- **FinTech & LogTech:** liquidação, split multi-serviço, acionamento de entregas e cross-sell entre verticais

---

## Decisão Arquitetural (PostgreSQL + Redis)

1. **Transactional Outbox no PostgreSQL (Zero Dual-Write):**
   - Toda mutação que precisa disparar evento grava o estado de negócio e o registro na tabela `outbox_events` (`id`, `tenant_id`, `aggregate_type`, `aggregate_id`, `event_type`, `payload_json`, `correlation_id`, `status`, `created_at`) dentro da **mesma transação ACID**.
2. **Relay Worker & Transporte via Redis:**
   - Um worker isolado consome `outbox_events` pendentes com `SELECT ... FOR UPDATE SKIP LOCKED` e despacha para **Redis Streams** ou filas **BullMQ / ARQ**, marcando o evento como publicado e aplicando retenção/expurgo periódico.
3. **Consumidores Idempotentes & DLQ:**
   - Todo consumidor registra eventos processados em `processed_events` com constraint `UNIQUE(consumer_name, event_id)`. Falhas após N tentativas com *exponential backoff + jitter* vão para **Dead Letter Queue (DLQ)** no Redis com alerta operacional (`PAT-007`) e comando seguro de *replay*.
4. **Saga com Ações Compensatórias:**
   - Processos multi-etapa seguem **Saga orquestrada** (estado persistido no PostgreSQL) onde cada passo define sua ação compensatória explícita (ex.: falha no pagamento → liberar reserva de estoque e cancelar pedido), nunca deixando transações distribuídas 2PC abertas entre serviços.

---

## Guardrails & Verificação (`@judith`)
- [ ] Eventos críticos são gravados em `outbox_events` na mesma transação PostgreSQL da entidade de domínio.
- [ ] Reenvio duplicado do mesmo `event_id` no consumidor é ignorado de forma idempotente (teste automatizado obrigatório).
- [ ] Falha simulada em etapa intermediária da Saga executa a compensação esperada e não deixa estado órfão.
- [ ] Eventos com erro permanente caem na DLQ sem travar a fila principal.

