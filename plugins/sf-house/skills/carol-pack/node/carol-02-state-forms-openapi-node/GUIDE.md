---
name: carol-02-state-forms-openapi-node
description: Estado volátil em memória (Zustand sem persistência sensível), validação Zod (.strict()), formulários resilientes, client OpenAPI 3.0 tipado e streams SSE/WebSocket para web/node.yaml (@carol).
---

# Sub-Skill Node: State, Forms & OpenAPI Client (`carol-02-state-forms-openapi-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (Zod `.strict()`, Zustand, React 18+, OpenAPI 3.0).
- **Herda:** `ADR-003`, `ADR-004`, `CAP-01` (Realtime), `CAP-07` (RAG/Streaming), `core/carol-05` (zero cookies permanentes e zero PII em storage).

## 2. Padrão Canônico de Execução
1. **Ponte Tipada OpenAPI 3.0 (`contracts/api.gen.ts`):**
   - Gerar tipos diretamente do `openapi.json` / `docs/SDD.md` do `@rj` (`openapi-typescript`) para garantir alinhamento estrito em projetos monostack Node e multi-stack (`backend: python` + `frontend: node`).
   - Validar respostas críticas da API e 100% dos inputs de formulário com **Zod (`.strict()`)**, rejeitando campos inesperados antes do envio.
2. **Zustand Estritamente Volátil em Memória (Zero `persist` Sensível):**
   - Manter no Zustand apenas estado de UI e contexto volátil em memória RAM (`authMemoryStore`, filtros ativos, notificações).
   - **PROIBIDO** acoplar `zustand/middleware` `persist` (que grava em `localStorage`/`sessionStorage`) em qualquer store contendo sessão, token, `tenant_id`, PII ou dados de negócio.
   - Expor ação obrigatória `resetAllVolatileStores()` disparada no logout, em `401 Unauthorized` e na troca de `tenant_id`.
3. **Formulários & Mutações Resilientes:**
   - Validar em tempo real com schema Zod compartilhado (ex.: React Hook Form + `zodResolver`), gerar `Idempotency-Key` (UUID v4) por tentativa de envio, desabilitar botão durante `isSubmitting` e mapear erros `422` (RFC 9457 `errors[]`) diretamente para cada campo do formulário.
   - Usar `AbortController` em buscas/filtros para descartar respostas fora de ordem (*race conditions* de UI).
4. **Realtime & Streaming (`CAP-01` / `CAP-07`):**
   - Em WebSocket/SSE, implementar reconexão com *exponential backoff + jitter*, reconciliação via `GET /sync?since=<cursor>`, deduplicação por `message_id` e encerramento obrigatório da conexão no `useEffect` cleanup e no logout.

## 3. Anti-Patterns (NUNCA)
- Usar `persist(..., { storage: createJSONStorage(() => localStorage) })` para dados de sessão, usuário ou tenant.
- Fazer `fetch` sem `AbortSignal.timeout(...)` ou sem validar erro HTTP (`if (!res.ok)`).
- Enviar valores monetários digitados como `float` inseguro em vez de converter deterministicamente para centavos inteiros (`amount_cents`) ou string decimal validada.

## 4. Gate Determinístico (`@judith`)
- [ ] Zero uso de `persist` middleware do Zustand ou `localStorage` com sessão/token/PII.
- [ ] `resetAllVolatileStores()` testado em `401` e logout garantindo limpeza completa da RAM.
- [ ] Formulários usam Zod `.strict()`, bloqueiam duplo submit com `Idempotency-Key` e exibem erros `422` por campo.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Formulário de criação de lançamento financeiro conectado a `POST /api/v1/ledger/entries`.
- **Saída:** `LedgerEntryForm` com `CreateEntrySchema = z.object({ amount_cents: z.number().int().positive(), description: z.string().min(3) }).strict()`, envio via `apiClient.post` com `Idempotency-Key`, sem gravar rascunho em `localStorage` e mapeando `422`/`409` na UI.

