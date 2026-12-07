---
name: rj-02-postgres-orms-python
description: Modelagem PostgreSQL snake_case, SQLAlchemy 2.0 Async + asyncpg + Alembic (expand-and-contract), locks with_for_update(skip_locked=True), pgvector e GeoAlchemy2/PostGIS para web/python.yaml (@rj).
---

# Sub-Skill Python: PostgreSQL & SQLAlchemy 2.0 Async (`rj-02-postgres-orms-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (PostgreSQL Supabase + SQLAlchemy 2.0 Async + `asyncpg` + Alembic).
- **Herda:** `ADR-003` (multi-tenant), `ADR-004` (PostgreSQL backbone), `CAP-04` (Ledger), `CAP-06` (Outbox), `CAP-07` (`pgvector`), `CAP-09` (`PostGIS`/estoque), `PAT-008` (*expand-and-contract*).

## 2. Padrão Canônico de Execução
1. **Modelos Declarativos SQLAlchemy 2.0 (`Mapped[]` / `mapped_column`) em `snake_case`:**
   - Tabelas e colunas 100% em `snake_case`; toda entidade de domínio possui `tenant_id: Mapped[UUID]` com índice composto (`Index("ix_<table>_tenant_created", "tenant_id", "created_at")`).
   - Valores monetários usam exclusivamente `BigInteger` (`amount_cents`) ou `Numeric(18, 4)` mapeado para `decimal.Decimal` — **zero `Float`**.
2. **Sessão Assíncrona, Transações ACID & Locks (`CAP-04`, `CAP-06`, `CAP-09`):**
   - Usar `create_async_engine(..., pool_pre_ping=True, pool_size=..., max_overflow=...)` + `async_sessionmaker(expire_on_commit=False)`.
   - Mutações críticas (estoque, ledger, outbox) rodam dentro de `async with session.begin():` usando `select(...).where(...).with_for_update(skip_locked=True)` e `CheckConstraint("available_qty >= 0")` no banco.
3. **Extensões Nativas (`pgvector`, `PostGIS`, `tsvector`):**
   - Declarar extensões em migração Alembic (`op.execute("CREATE EXTENSION IF NOT EXISTS vector")`), usar `pgvector.sqlalchemy.Vector(768)` e `geoalchemy2.Geography(geometry_type="POINT", srid=4326)` com índices HNSW/GiST/GIN.
   - **Isolamento Inegociável:** Toda query vetorial ou espacial inclui `.where(Model.tenant_id == tenant_id)` (e `SET LOCAL app.current_tenant_id` quando RLS estiver ativo).
4. **Migrações Alembic *Expand-and-Contract* & Anti-N+1:**
   - Migrações destrutivas (`drop_column`, `alter_column` incompatível) são proibidas em uma única release (`PAT-008`).
   - Em relacionamentos assíncronos, **proibido lazy loading implícito** (`lazy="raise"` por padrão); carregar explicitamente com `selectinload()` / `joinedload()` evitando N+1.

## 3. Anti-Patterns (NUNCA)
- Usar `text(f"SELECT ... {user_input}")` (SQL Injection — sempre usar bind parameters `text("... :tid").bindparams(tid=...)`).
- Usar driver síncrono (`psycopg2`) dentro de rotas `async def` do FastAPI (bloqueia o event loop).
- Executar `session.get(Model, entity_id)` sem validar `entity.tenant_id == auth.tenant_id` (BOLA/IDOR).

## 4. Gate Determinístico (`@judith`)
- [ ] `alembic upgrade head` e `alembic check` passam sem erros; 100% `snake_case`, `tenant_id` indexado e zero `FLOAT` monetário.
- [ ] Zero queries com f-string SQL e zero `lazy` loading implícito em rotas async.
- [ ] Testes de integração comprovam transação atômica (`outbox_events` + entidade) e zero *overselling* concorrente.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`SDD.md`):** Busca RAG multi-tenant em `document_chunks` (`CAP-07`) com `pgvector`.
- **Saída:** `stmt = select(DocumentChunk).where(DocumentChunk.tenant_id == ctx.tenant_id).order_by(DocumentChunk.embedding.cosine_distance(query_vec)).limit(5)` + índice HNSW em migração Alembic e teste negativo garantindo que `tenant_a` nunca lê chunks de `tenant_b`.

