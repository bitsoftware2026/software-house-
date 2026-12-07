# CAP-01: Arquétipo de Arquitetura — Realtime & Omnichannel

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Micro-serviços de atendimento simultâneo, filas de conversas e coordenação em tempo real exigem sincronização instantânea entre múltiplos operadores sem perda de mensagens, sem condições de corrida (*race conditions*) na atribuição de atendimentos e com isolamento rigoroso por `tenant_id`.

### Micro-Serviços Aplicáveis
- **ComTech:** `OmniDesk Central`, `ComunidadeSentinel`
- **Saúde:** `PlantãoSwap`

---

## Decisão Arquitetural

1. **Transporte em Tempo Real com Fallback:**
   - Utilizar **WebSockets** (ou Server-Sent Events para fluxos unidirecionais) autenticados via JWT no handshake inicial, vinculados a salas isoladas por `tenant:{tenant_id}` (nunca salas globais sem validação de permissão).
   - Manter reconciliação de estado via REST (`GET /sync?since=<cursor>`) ao reconectar após queda de rede.
2. **Estado Distribuído e Backplane:**
   - Usar **Redis Pub/Sub** (ou Redis Streams) como backplane para escalar múltiplas instâncias da API mantendo presença online, digitação e entrega de eventos sincronizados.
3. **Distribuição Atômica de Filas (Zero Dupla Atribuição):**
   - A atribuição de um ticket/lead/plantão a um operador usa lock otimista (`version` / `SELECT ... FOR UPDATE SKIP LOCKED`) no banco relacional, garantindo que dois operadores nunca assumam o mesmo atendimento simultaneamente.
4. **Notas Internas & Isolamento de Visibilidade:**
   - Mensagens internas (`visibility = "internal"`) são segregadas na camada de persistência e **nunca** entram no pipeline de disparo externo (WhatsApp/SMS/E-mail).

---

## Guardrails & Verificação (`@judith`)
- [ ] Handshake WebSocket rejeita conexões sem JWT válido ou com `tenant_id` divergente (`401`/`403`).
- [ ] Teste de concorrência comprova que 2 requisições simultâneas para assumir o mesmo item aprovam apenas 1 (`200` + `409 Conflict`).
- [ ] Reconexão recupera mensagens perdidas sem duplicação (idempotência por `message_id`).

