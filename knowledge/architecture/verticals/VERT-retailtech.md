# VERT-RETAILTECH: Perfil Arquitetural & Compliance — Vertical RetailTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de varejo físico e digital, gestão de catálogo multi-loja, controle de estoque concorrente, sincronização de marketplaces/ERPs, precificação dinâmica, fidelidade e emissão fiscal varejista.
- **Slug oficial:** `retailtech`

### Arquétipos Técnicos Herdados
- `CAP-09` (Catálogo, Estoque Concorrente & FTS) + `CAP-06` (Outbox & Saga de Pedido) + `CAP-04` (Ledger/Split/Financeiro) + `CAP-10` (BI de Vendas & Coortes) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical RetailTech

1. **Invariante Absoluta de Estoque (Zero Overselling):**
   - Toda reserva ou baixa de SKU usa transação ACID no PostgreSQL (`SELECT ... FOR UPDATE` + `CHECK (available_qty >= 0)` em `CAP-09`) com reserva temporária por TTL no checkout, impedindo venda duplicada em picos promocionais (Black Friday / lives).
2. **Orquestração de Pedidos via Outbox + Saga (`CAP-06`):**
   - O ciclo `Reserva → Pagamento (PaymentGatewayAdapter) → Emissão Fiscal (NF-e/NFC-e) → Expedição` roda via `outbox_events` + workers Redis com ações compensatórias explícitas (falha no pagamento ou estorno devolve estoque automaticamente).
3. **Precisão Monetária & Integração Resiliente com ERPs/Marketplaces:**
   - Preços, descontos, frete, impostos e cupons operam estritamente em `BIGINT` (centavos) ou `DECIMAL` (`CAP-04`), sempre validados server-side (anti-tampering `ADR-003`).
   - Webhooks e sincronizadores de marketplaces/ERPs aplicam rate limiting e circuit breaker no Redis (`ADR-004`), evitando bloqueio de loja sob picos de tráfego.
4. **Ecossistema de Cross-Sell Nativo:**
   - Schema canônico de SKU, pedido e cliente integrando catálogo/estoque ↔ cobrança/anti-chargeback (`VERT-fintech`), recuperação de carrinho/mensageria (`VERT-comtech`) e rastreio de entrega (`VERT-logtech`).

---

## Guardrails & Verificação (`@judith`)
- [ ] Teste de concorrência comprova zero *overselling* com múltiplas requisições simultâneas no último item de estoque.
- [ ] Falha simulada de pagamento aciona compensação da Saga liberando a reserva sem intervenção manual.
- [ ] Zero `float` em preços, descontos, frete ou totais de pedido; webhooks de marketplace/pagamento 100% idempotentes.

