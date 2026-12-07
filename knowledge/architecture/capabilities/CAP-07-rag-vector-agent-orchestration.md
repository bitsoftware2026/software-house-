# CAP-07: Arquétipo de Arquitetura — RAG Multi-Tenant, Vetores & Agentes IA

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Micro-serviços que respondem sobre bases documentais privadas (contratos, jurisprudência, apostilas, manuais de suporte, regras fiscais ou editais) precisam combinar **busca semântica com isolamento rigoroso por `tenant_id`**, **citação verificável** (mitigando alucinações) e **controle estrito de custo/latência de LLMs** (`PAT-006`).

### Micro-Serviços Aplicáveis
- **LegalTech & GovTech:** pesquisa de jurisprudência, contratos, licitações e diários oficiais
- **EduTech, Accountech & Customer:** tutores IA, consultor fiscal/contábil e base de suporte inteligente

---

## Decisão Arquitetural (PostgreSQL `pgvector` + Redis)

1. **Busca Híbrida Isolada no PostgreSQL (`pgvector` + Full-Text):**
   - Embeddings ficam em tabelas `snake_case` com `tenant_id` obrigatório e índice vetorial (**HNSW** ou **IVFFlat**) combinado com busca lexical (`tsvector` + GIN) e *Reciprocal Rank Fusion (RRF)*.
   - **Isolamento Inegociável:** Toda consulta vetorial filtra explicitamente por `tenant_id` extraído do JWT (e RLS quando habilitado), impedindo vazamento semântico entre clientes.
2. **Pipeline Assíncrono de Ingestão & Chunking:**
   - Extração, limpeza, *chunking* com sobreposição e geração de embeddings rodam em **workers assíncronos via Redis (ARQ/Celery ou BullMQ)**, nunca bloqueando a requisição HTTP de upload.
3. **Cache Semântico, Quotas & Circuit Breaker no Redis:**
   - Perguntas recorrentes por tenant utilizam cache no Redis com TTL configurável e invalidação ao atualizar documentos.
   - Antes de invocar qualquer LLM externo, valida-se a quota do tenant (`PAT-006`) e aplica-se timeout + fallback de modelo via circuit breaker (`ADR-004`).
4. **Citation Grounding & Proteção contra Prompt Injection:**
   - Respostas baseadas em documentos retornam metadados de fonte (`document_id`, `chunk_id`, trecho/página). Conteúdo recuperado é delimitado como dado não confiável (separado das instruções de sistema) e PII sensível é sanitizada antes do envio externo quando exigido pela vertical.

---

## Guardrails & Verificação (`@judith`)
- [ ] Teste negativo cross-tenant comprova que busca vetorial do Tenant A jamais retorna chunks do Tenant B.
- [ ] Pipeline de indexação roda 100% assíncrono em worker Redis e é idempotente por `document_hash`.
- [ ] Chamadas a LLM respeitam hard cap de tokens/créditos por tenant e possuem timeout + fallback testados.
- [ ] Respostas RAG incluem referências verificáveis de fonte ou respondem explicitamente quando não há evidência na base.

