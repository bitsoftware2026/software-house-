# VERT-AUTOTECH: Perfil Arquitetural & Compliance — Vertical AutoTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços para oficinas mecânicas, centros automotivos, gestão de frotas, vistorias veiculares, manutenção preventiva, orçamento/aprovação digital de ordens de serviço (OS) e catálogo de peças.
- **Slug oficial:** `autotech`

### Arquétipos Técnicos Herdados
- `CAP-08` (Workflow/FSM de Ordem de Serviço & Aprovação) + `CAP-05` (Vistoria Fotográfica/Laudos Async) + `CAP-09` (Catálogo de Peças, Estoque & Geo) + `CAP-03` (Lembretes de Revisão/Aprovação) + `CAP-04` (Orçamento/Financeiro) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical AutoTech

1. **Rastreabilidade Imutável por Veículo & Ordem de Serviço (`CAP-08`):**
   - Toda OS segue máquina de estados determinística (`check_in → diagnosis → awaiting_approval → in_service → quality_check → delivered`) com histórico imutável vinculado a `vehicle_id` (placa/chassi normalizados), quilometragem e aprovação auditável do cliente (timestamp + IP/hash).
2. **Laudos & Vistorias Fotográficas com Cadeia de Integridade (`CAP-05`):**
   - Fotos e vídeos de entrada/saída do veículo (avarias, hodômetro, peças substituídas) sobem via Presigned URL com validação de *magic bytes*, hash SHA-256 e metadados de data/hora, blindando a oficina contra disputas.
3. **Precisão em Orçamentos, Peças & Mão de Obra:**
   - Valores de peças, horas técnicas, descontos e comissões usam `BIGINT` (centavos) / `DECIMAL` (`CAP-04`) e baixa atômica de estoque de peças no PostgreSQL (`CAP-09`).
4. **Proteção de Dados Veiculares (LGPD) & Cross-Sell Nativo:**
   - Dados de proprietário (CPF, telefone, RENAVAM, endereço) são segregados por `tenant_id` e mascarados em links públicos de aprovação de orçamento. Conecta nativamente com `VERT-fintech` (cobrança/split/NFS-e), `VERT-comtech` (aviso de revisão preventiva) e `VERT-logtech` (manutenção de frotas).

---

## Guardrails & Verificação (`@judith`)
- [ ] Transições de OS rejeitam pular aprovação do cliente quando obrigatória e registram `actor_id` + `workflow_transitions`.
- [ ] Mídias de vistoria são privadas por `tenant_id` (Presigned URLs efêmeras) e não trafegam pela memória da API.
- [ ] Orçamentos e baixas de estoque de peças operam sem `float` e sem *overselling* (`CAP-04` / `CAP-09`).

