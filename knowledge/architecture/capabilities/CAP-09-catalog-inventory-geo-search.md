# CAP-09: Arquétipo de Arquitetura — Catalog, Inventory Concurrency & Geo Search

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Micro-serviços de catálogo, reservas, estoque, frotas ou ofertas locais enfrentam dois desafios opostos: **alto volume de leitura/busca** (filtros, texto livre, proximidade geográfica) e **escritas altamente concorrentes** sobre recursos escassos (última unidade de estoque, última vaga de turma ou veículo disponível), onde condições de corrida causam *overselling* e prejuízo direto.

### Micro-Serviços Aplicáveis
- **RetailTech:** catálogos multi-loja, controle de estoque e integração com marketplaces
- **LogTech, AutoTech & EduTech:** rastreamento de frotas/rotas, peças/oficinas próximas e reserva de vagas

---

## Decisão Arquitetural (PostgreSQL `PostGIS` + Redis)

1. **Separação Pragmática Leitura/Escrita (CQRS Leve com Redis):**
   - Consultas de catálogo usam cache *read-through* no **Redis** (`tenant:{tenant_id}:catalog:...`) com TTL curto e invalidação determinística em eventos de atualização de preço/estoque.
2. **Reserva Atômica com TTL no PostgreSQL (Zero Overselling):**
   - Baixas e reservas de estoque/vagas ocorrem exclusivamente no PostgreSQL com `SELECT ... FOR UPDATE` (ou `UPDATE ... WHERE available_qty >= $qty RETURNING available_qty`), garantindo invariante `available_qty >= 0` por `CHECK` constraint no banco.
   - Reservas temporárias de checkout criam registro em `inventory_reservations` com `expires_at` e expiração automática via worker Redis + reconciliação periódica.
3. **Busca Full-Text & Geoespacial Nativa no PostgreSQL:**
   - Busca textual e facetada usa `tsvector` + índice **GIN** (com `unaccent` para português).
   - Consultas por raio, rotas, geocercas e pontos próximos utilizam extensão **PostGIS** (`GEOGRAPHY(Point, 4326)`) com índice espacial **GiST**, sem necessidade de motor de busca externo no MVP (`ADR-004`).
4. **Paginação por Cursor & Proteção contra Queries Pesadas:**
   - Listagens de alto volume usam paginação *keyset/cursor* (evitando `OFFSET` profundo) e teto máximo de itens por página validado em Zod/Pydantic.

---

## Guardrails & Verificação (`@judith`)
- [ ] Constraint `CHECK (available_qty >= 0)` ativa no PostgreSQL + teste de concorrência provando zero *overselling* sob requisições simultâneas.
- [ ] Reservas expiradas liberam estoque automaticamente sem intervenção manual.
- [ ] Consultas de busca e geo filtram obrigatoriamente por `tenant_id` e utilizam índices GIN/GiST verificados.
- [ ] Cache Redis é invalidado em mutações de catálogo e respeita latência P95 `< 300ms`.

