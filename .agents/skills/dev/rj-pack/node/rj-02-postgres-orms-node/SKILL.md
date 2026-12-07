---
name: rj-02-postgres-orms-node
description: Modelagem PostgreSQL snake_case, Prisma ORM + Migrate (expand-and-contract), transações ACID, locks FOR UPDATE SKIP LOCKED, pgvector e PostGIS para stack_ref web/node.yaml (@rj).
---

# Sub-Skill Node: PostgreSQL & Prisma ORM (`rj-02-postgres-orms-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (PostgreSQL Supabase + Prisma ORM + Prisma Migrate).
- **Herda:** `ADR-003` (multi-tenant), `ADR-004` (PostgreSQL backbone), `CAP-04` (Ledger), `CAP-06` (Outbox), `CAP-07` (`pgvector`), `CAP-09` (`PostGIS`/estoque), `PAT-008` (*expand-and-contract*).

## 2. Padrão Canônico de Execução
1. **Schema Prisma em `snake_case` + Multi-Tenancy:**
   - Toda tabela usa `@@map("nome_plural_snake")` e colunas usam `@map("col_snake")` garantindo 100% `snake_case` no PostgreSQL.
   - Toda entidade de domínio possui `tenantId String @map("tenant_id")`, índice composto `@@index([tenantId, createdAt])` e chaves únicas escopadas por tenant (`@@unique([tenantId, externalId])`).
   - Valores monetários usam exclusivamente `BigInt` (`amount_cents`) ou `Decimal @db.Decimal(18, 4)` — **zero `Float`**.
2. **Transações ACID, Locks & Outbox (`CAP-04`, `CAP-06`, `CAP-09`):**
   - Operações críticas (estoque, ledger, outbox) rodam dentro de `prisma.$transaction(async (tx) => { ... })`.
   - Para evitar *race conditions* (atribuição de fila `CAP-01`, relay de `outbox_events` `CAP-06`, reserva de estoque `CAP-09`), usar `tx.$queryRaw` parametrizado com `SELECT ... FOR UPDATE SKIP LOCKED` + constraints `CHECK (available_qty >= 0)` via migração SQL.
3. **Extensões Nativas (`pgvector`, `PostGIS`, `tsvector`):**
   - Declarar extensões em migração SQL do Prisma (`CREATE EXTENSION IF NOT EXISTS vector/postgis/unaccent`), usar `Unsupported("vector(768)")` / `Unsupported("geography(Point, 4326)")` e consultar via `$queryRaw` **sempre parametrizado** (`Prisma.sql`) e **sempre filtrando `WHERE tenant_id = ${tenantId}`**.
4. **Migrações *Expand-and-Contract* & Performance:**
   - Nunca rodar `DROP COLUMN`/`RENAME COLUMN` destrutivo em produção na mesma release (`PAT-008`).
   - Evitar N+1 com `include`/`select` explícitos, usar paginação por cursor e singleton de `PrismaClient` com pool compatível com PgBouncer.

## 3. Anti-Patterns (NUNCA)
- Usar `$queryRawUnsafe` com interpolação de strings (risco de SQL Injection).
- Consultar `findUnique({ where: { id } })` sem validar/filtrar `tenantId` (`findFirst({ where: { id, tenantId } })`).
- Usar `Float` para dinheiro ou `prisma db push` em produção (sempre usar `prisma migrate deploy`).

## 4. Gate Determinístico (`@judith`)
- [ ] `prisma validate` passa e migrações SQL possuem 100% `snake_case`, `tenant_id` indexado e zero `DOUBLE PRECISION`/`FLOAT` financeiro.
- [ ] Zero ocorrências de `$queryRawUnsafe` ou queries de domínio sem filtro `tenantId`.
- [ ] Testes de integração validam transação atômica (`outbox_events` + entidade) e concorrência sem *overselling*.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`SDD.md`):** Tabela `outbox_events` e baixa atômica de estoque (`CAP-06` + `CAP-09`).
- **Saída:** Model Prisma com `@@map("outbox_events")`, `@@index([status, createdAt])` + `prisma.$transaction` executando `UPDATE inventory SET available_qty = available_qty - $qty WHERE id = $id AND tenant_id = $tid AND available_qty >= $qty RETURNING available_qty` e inserindo o evento em `outbox_events` na mesma transação.

